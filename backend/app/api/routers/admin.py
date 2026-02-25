"""Admin router — superadmin-only endpoints."""

from pydantic import BaseModel
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_superadmin
from app.db.models.user import User, UserRole
from app.db.models.funpay_account import FunPayAccount
from app.db.models.message import Message
from app.db.models.chat import Chat

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ── Schemas ───────────────────────────────────────────


class UserSummary(BaseModel):
    id: str
    email: str
    role: str
    accounts_count: int
    created_at: str


class PlatformStats(BaseModel):
    total_users: int
    total_accounts: int
    total_chats: int
    total_messages: int


# ── Endpoints ─────────────────────────────────────────


@router.get("/users", response_model=list[UserSummary])
async def list_users(
    admin: User = Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db),
):
    """List all users with their account counts."""
    result = await db.execute(
        select(User, func.count(FunPayAccount.id).label("acc_count"))
        .outerjoin(FunPayAccount, FunPayAccount.owner_user_id == User.id)
        .group_by(User.id)
        .order_by(User.created_at.desc())
    )
    users = []
    for row in result.all():
        u = row[0]
        acc_count = row[1]
        users.append(
            UserSummary(
                id=str(u.id),
                email=u.email,
                role=u.role.value,
                accounts_count=acc_count,
                created_at=u.created_at.isoformat(),
            )
        )
    return users


@router.get("/users/{user_id}/dialogs")
async def get_user_dialogs(
    user_id: str,
    admin: User = Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db),
):
    """Get dialogs for a specific user (superadmin only)."""
    result = await db.execute(
        select(Chat)
        .join(FunPayAccount, Chat.funpay_account_id == FunPayAccount.id)
        .where(FunPayAccount.owner_user_id == user_id)
        .order_by(Chat.last_message_at.desc().nullslast())
    )
    chats = result.scalars().all()

    return [
        {
            "id": str(c.id),
            "funpay_chat_id": c.funpay_chat_id,
            "counterparty_name": c.counterparty_name,
            "last_message_at": c.last_message_at.isoformat() if c.last_message_at else None,
        }
        for c in chats
    ]


@router.get("/stats", response_model=PlatformStats)
async def platform_stats(
    admin: User = Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db),
):
    """Get overall platform statistics."""
    users_count = (await db.execute(select(func.count(User.id)))).scalar()
    accounts_count = (await db.execute(select(func.count(FunPayAccount.id)))).scalar()
    chats_count = (await db.execute(select(func.count(Chat.id)))).scalar()
    messages_count = (await db.execute(select(func.count(Message.id)))).scalar()

    return PlatformStats(
        total_users=users_count,
        total_accounts=accounts_count,
        total_chats=chats_count,
        total_messages=messages_count,
    )
