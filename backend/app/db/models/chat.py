"""Chat model — FunPay conversation."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Chat(Base):
    __tablename__ = "chats"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    funpay_chat_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    funpay_account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("funpay_accounts.id", ondelete="CASCADE"))
    counterparty_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    looking_link: Mapped[str | None] = mapped_column(Text, nullable=True)
    looking_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_message_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    funpay_account = relationship("FunPayAccount", back_populates="chats")
    messages = relationship("Message", back_populates="chat", lazy="noload", order_by="Message.created_at")
