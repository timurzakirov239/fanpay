"""Dialogs router — list chats, view messages, send manual reply."""

from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_db, get_current_user
from app.db.models.user import User
from app.db.models.funpay_account import FunPayAccount
from app.db.models.chat import Chat
from app.db.models.message import Message

router = APIRouter(prefix="/api/dialogs", tags=["dialogs"])


# ── Schemas ───────────────────────────────────────────


class ChatSummary(BaseModel):
    id: str
    funpay_chat_id: str
    counterparty_name: str | None
    looking_text: str | None
    last_message_at: str | None
    message_count: int = 0


class MessageResponse(BaseModel):
    id: str
    direction: str
    author_id: str
    text: str
    created_at: str
    meta: dict | None = None


class SendRequest(BaseModel):
    text: str


# ── Endpoints ─────────────────────────────────────────


@router.get("", response_model=list[ChatSummary])
async def list_dialogs(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """List all chats for the current user's FunPay account."""
    result = await db.execute(
        select(Chat, func.count(Message.id).label("msg_count"))
        .join(FunPayAccount, Chat.funpay_account_id == FunPayAccount.id)
        .outerjoin(Message, Message.chat_id == Chat.id)
        .where(FunPayAccount.owner_user_id == user.id)
        .group_by(Chat.id)
        .order_by(Chat.last_message_at.desc().nullslast())
    )

    chats = []
    for row in result.all():
        chat = row[0]
        msg_count = row[1]
        chats.append(
            ChatSummary(
                id=str(chat.id),
                funpay_chat_id=chat.funpay_chat_id,
                counterparty_name=chat.counterparty_name,
                looking_text=chat.looking_text,
                last_message_at=chat.last_message_at.isoformat() if chat.last_message_at else None,
                message_count=msg_count,
            )
        )
    return chats


@router.get("/{chat_id}", response_model=list[MessageResponse])
async def get_dialog_messages(
    chat_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all messages in a chat (ownership verified)."""
    result = await db.execute(
        select(Chat)
        .join(FunPayAccount, Chat.funpay_account_id == FunPayAccount.id)
        .where(Chat.id == chat_id, FunPayAccount.owner_user_id == user.id)
    )
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")

    msgs_result = await db.execute(
        select(Message).where(Message.chat_id == chat.id).order_by(Message.created_at)
    )
    messages = msgs_result.scalars().all()

    return [
        MessageResponse(
            id=str(m.id),
            direction=m.direction.value,
            author_id=m.author_id,
            text=m.text,
            created_at=m.created_at.isoformat(),
            meta=m.meta,
        )
        for m in messages
    ]


@router.post("/{chat_id}/send")
async def send_manual_message(
    chat_id: str,
    body: SendRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a manual message through FunPay (for admin testing)."""
    # Verify ownership
    result = await db.execute(
        select(Chat)
        .join(FunPayAccount, Chat.funpay_account_id == FunPayAccount.id)
        .where(Chat.id == chat_id, FunPayAccount.owner_user_id == user.id)
    )
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")

    # TODO: Actually send via FunPayAPI
    # from app.funpay.client import FunPayClient
    # client = FunPayClient(account)
    # await client.send_message(chat.funpay_chat_id, body.text)

    return {"status": "ok", "message": "Manual send stub — FunPayAPI not yet integrated"}
