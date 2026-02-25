"""Event handlers — process FunPay events (NEW_MESSAGE, etc.)."""

from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.models.chat import Chat
from app.db.models.message import Message, MessageDirection
from app.db.models.llm_run import LLMRun
from app.db.session import async_session_factory
from app.llm.mock import MockProvider
from app.llm.policy import validate_and_sanitize
from app.llm.provider import GenerateInput, ChatMessage, LotContext, SimilarCase
from app.rag.embeddings import get_embedding_provider
from app.rag.retrieve import retrieve_similar_messages
from app.worker.escalation import should_escalate, create_escalation_notification

logger = get_logger("worker.handlers")


async def handle_new_message(
    funpay_chat_id: str,
    funpay_message_id: str,
    author_id: str,
    text: str,
    account_id: uuid.UUID,
    own_account_id: str,
) -> None:
    """Full pipeline for processing a new inbound message.

    1. Save inbound message
    2. Build RAG context (embed + retrieve similar)
    3. Generate LLM reply
    4. Check for escalation
    5. Policy sanitize
    6. Send reply (or escalate)
    7. Save outbound + metrics
    """
    # Skip own messages
    if author_id == own_account_id:
        return

    start_time = time.time()

    async with async_session_factory() as db:
        # ── 1. Check for duplicate ──────────────────────────────
        existing = await db.execute(
            select(Message).where(Message.funpay_message_id == funpay_message_id)
        )
        if existing.scalar_one_or_none():
            logger.debug("duplicate_message", funpay_message_id=funpay_message_id)
            return

        # ── 2. Ensure chat exists ───────────────────────────────
        chat_result = await db.execute(
            select(Chat).where(Chat.funpay_chat_id == funpay_chat_id)
        )
        chat = chat_result.scalar_one_or_none()
        if not chat:
            chat = Chat(
                funpay_chat_id=funpay_chat_id,
                funpay_account_id=account_id,
                last_message_at=datetime.now(timezone.utc),
            )
            db.add(chat)
            await db.flush()

        # ── 3. Save inbound message ─────────────────────────────
        embedding_provider = get_embedding_provider()
        msg_embedding = await embedding_provider.embed(text)

        inbound_msg = Message(
            chat_id=chat.id,
            funpay_message_id=funpay_message_id,
            direction=MessageDirection.inbound,
            author_id=author_id,
            text=text,
            embedding=msg_embedding,
        )
        db.add(inbound_msg)
        await db.flush()

        # Update chat timestamp
        chat.last_message_at = datetime.now(timezone.utc)

        # ── 4. Retrieve similar cases (RAG) ─────────────────────
        similar_cases = await retrieve_similar_messages(
            db=db,
            query_embedding=msg_embedding,
            account_id=account_id,
            exclude_message_id=inbound_msg.id,
            top_k=5,
        )

        # ── 5. Build chat history ───────────────────────────────
        recent_msgs = await db.execute(
            select(Message)
            .where(Message.chat_id == chat.id)
            .order_by(Message.created_at.desc())
            .limit(10)
        )
        chat_history = []
        for m in reversed(recent_msgs.scalars().all()):
            role = "buyer" if m.direction == MessageDirection.inbound else "seller"
            chat_history.append(ChatMessage(role=role, text=m.text, ts=m.created_at.isoformat()))

        # ── 6. Generate LLM reply ──────────────────────────────
        llm_input = GenerateInput(
            chat_history=chat_history,
            lot_context=None,  # TODO: fetch from lot table
            similar_cases=[SimilarCase(**c) for c in similar_cases],
            settings={"max_reply_len": 600, "tone": "friendly"},
        )

        # Use MockProvider for now
        llm = MockProvider()
        llm_output = await llm.generate_reply(llm_input)

        latency_ms = int((time.time() - start_time) * 1000)

        # ── 7. Check escalation ─────────────────────────────────
        if llm_output.should_escalate or should_escalate(llm_output.reply):
            await create_escalation_notification(
                db=db,
                account_id=account_id,
                chat_id=chat.id,
                buyer_message=text,
            )
            logger.info("escalated", chat_id=str(chat.id), reason="llm_escalate")
            await db.commit()
            return

        # ── 8. Policy sanitize ──────────────────────────────────
        sanitized_reply, policy_flags = validate_and_sanitize(llm_output.reply)

        # ── 9. Send reply ───────────────────────────────────────
        # TODO: Actually send via FunPayClient
        # await client.send_message(chat.funpay_chat_id, sanitized_reply)
        logger.info("reply_generated", chat_id=str(chat.id), reply_len=len(sanitized_reply))

        # ── 10. Save outbound message + metrics ─────────────────
        outbound_msg = Message(
            chat_id=chat.id,
            funpay_message_id=f"bot_{uuid.uuid4().hex[:12]}",
            direction=MessageDirection.outbound,
            author_id=own_account_id,
            text=sanitized_reply,
        )
        db.add(outbound_msg)
        await db.flush()

        llm_run = LLMRun(
            message_id=inbound_msg.id,
            model_name=llm_output.model_name,
            prompt_tokens=llm_output.prompt_tokens,
            completion_tokens=llm_output.completion_tokens,
            latency_ms=latency_ms,
            policy_flags=policy_flags if policy_flags else None,
        )
        db.add(llm_run)

        await db.commit()
        logger.info(
            "message_processed",
            chat_id=str(chat.id),
            latency_ms=latency_ms,
            policy_flags=list(policy_flags.keys()) if policy_flags else [],
        )
