"""Escalation logic — decide when to escalate to the seller."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.models.funpay_account import FunPayAccount
from app.db.models.notification import Notification, NotificationType

logger = get_logger("worker.escalation")

ESCALATE_MARKER = "[ESCALATE]"


def should_escalate(reply: str) -> bool:
    """Check if the LLM reply indicates the bot should escalate.

    Returns True if escalation is needed.
    """
    if not reply or not reply.strip():
        return True

    if ESCALATE_MARKER in reply:
        return True

    return False


async def create_escalation_notification(
    db: AsyncSession,
    account_id: uuid.UUID,
    chat_id: uuid.UUID,
    buyer_message: str,
) -> None:
    """Create a notification to alert the seller about an escalation."""
    # Get the account owner
    result = await db.execute(
        select(FunPayAccount.owner_user_id).where(FunPayAccount.id == account_id)
    )
    owner_id = result.scalar_one_or_none()
    if not owner_id:
        logger.error("escalation_no_owner", account_id=str(account_id))
        return

    notification = Notification(
        user_id=owner_id,
        type=NotificationType.escalation,
        title="Требуется ваш ответ",
        body=f"Покупатель написал: «{buyer_message[:200]}». Бот не смог уверенно ответить и передал вопрос вам.",
        chat_id=chat_id,
    )
    db.add(notification)
    await db.flush()

    logger.info("escalation_created", user_id=str(owner_id), chat_id=str(chat_id))
