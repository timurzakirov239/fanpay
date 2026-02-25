"""Analytics router — overview metrics."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.db.models.user import User
from app.db.models.funpay_account import FunPayAccount
from app.db.models.chat import Chat
from app.db.models.message import Message, MessageDirection
from app.db.models.llm_run import LLMRun
from app.db.models.notification import Notification, NotificationType

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/overview")
async def analytics_overview(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get analytics overview for the current user's account."""
    now = datetime.now(timezone.utc)
    day_ago = now - timedelta(days=1)
    week_ago = now - timedelta(days=7)

    # Get user's account
    acc_result = await db.execute(
        select(FunPayAccount.id).where(FunPayAccount.owner_user_id == user.id)
    )
    account_id = acc_result.scalar_one_or_none()
    if not account_id:
        return {
            "messages_inbound_24h": 0,
            "messages_inbound_7d": 0,
            "messages_outbound_24h": 0,
            "messages_outbound_7d": 0,
            "avg_reply_latency_ms": None,
            "escalation_count_24h": 0,
        }

    # Chat IDs for this account
    chat_ids_q = select(Chat.id).where(Chat.funpay_account_id == account_id)

    # Inbound 24h
    r = await db.execute(
        select(func.count(Message.id))
        .where(Message.chat_id.in_(chat_ids_q), Message.direction == MessageDirection.inbound, Message.created_at >= day_ago)
    )
    inbound_24h = r.scalar()

    # Inbound 7d
    r = await db.execute(
        select(func.count(Message.id))
        .where(Message.chat_id.in_(chat_ids_q), Message.direction == MessageDirection.inbound, Message.created_at >= week_ago)
    )
    inbound_7d = r.scalar()

    # Outbound 24h
    r = await db.execute(
        select(func.count(Message.id))
        .where(Message.chat_id.in_(chat_ids_q), Message.direction == MessageDirection.outbound, Message.created_at >= day_ago)
    )
    outbound_24h = r.scalar()

    # Outbound 7d
    r = await db.execute(
        select(func.count(Message.id))
        .where(Message.chat_id.in_(chat_ids_q), Message.direction == MessageDirection.outbound, Message.created_at >= week_ago)
    )
    outbound_7d = r.scalar()

    # Avg latency
    r = await db.execute(
        select(func.avg(LLMRun.latency_ms))
        .join(Message, LLMRun.message_id == Message.id)
        .where(Message.chat_id.in_(chat_ids_q), LLMRun.created_at >= week_ago)
    )
    avg_latency = r.scalar()

    # Escalations 24h
    r = await db.execute(
        select(func.count(Notification.id))
        .where(
            Notification.user_id == user.id,
            Notification.type == NotificationType.escalation,
            Notification.created_at >= day_ago,
        )
    )
    escalations_24h = r.scalar()

    return {
        "messages_inbound_24h": inbound_24h,
        "messages_inbound_7d": inbound_7d,
        "messages_outbound_24h": outbound_24h,
        "messages_outbound_7d": outbound_7d,
        "avg_reply_latency_ms": round(avg_latency) if avg_latency else None,
        "escalation_count_24h": escalations_24h,
    }
