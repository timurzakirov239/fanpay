"""RAG retrieval — find similar messages using pgvector cosine similarity."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.models.message import Message, MessageDirection
from app.db.models.chat import Chat

logger = get_logger("rag.retrieve")


async def retrieve_similar_messages(
    db: AsyncSession,
    query_embedding: list[float],
    account_id: UUID,
    exclude_message_id: UUID | None = None,
    top_k: int = 5,
) -> list[dict]:
    """Find top-K similar inbound messages for the same FunPay account.

    Returns list of dicts with:
    - buyer_text: the similar inbound message
    - seller_reply: the first outbound reply in that chat
    - similarity: cosine similarity score
    """
    # Build the query using pgvector cosine distance operator
    embedding_str = "[" + ",".join(str(v) for v in query_embedding) + "]"

    query = (
        select(
            Message.id,
            Message.text,
            Message.chat_id,
            Message.created_at,
            text(f"embedding <=> '{embedding_str}'::vector AS distance"),
        )
        .join(Chat, Message.chat_id == Chat.id)
        .where(
            Chat.funpay_account_id == account_id,
            Message.direction == MessageDirection.inbound,
            Message.embedding.isnot(None),
        )
    )

    if exclude_message_id:
        query = query.where(Message.id != exclude_message_id)

    query = query.order_by(text("distance")).limit(top_k)

    result = await db.execute(query)
    rows = result.all()

    similar_cases = []
    for row in rows:
        msg_id, buyer_text, chat_id, created_at, distance = row

        # Find the first outbound reply after this inbound message
        reply_result = await db.execute(
            select(Message.text)
            .where(
                Message.chat_id == chat_id,
                Message.direction == MessageDirection.outbound,
                Message.created_at > created_at,
            )
            .order_by(Message.created_at)
            .limit(1)
        )
        seller_reply = reply_result.scalar_one_or_none()

        similar_cases.append(
            {
                "buyer_text": buyer_text,
                "seller_reply": seller_reply or "(no reply found)",
                "similarity": round(1 - distance, 4) if distance else 0,
            }
        )

    logger.info("retrieved_similar", count=len(similar_cases), account_id=str(account_id))
    return similar_cases
