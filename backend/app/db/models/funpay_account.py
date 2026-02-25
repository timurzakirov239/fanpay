"""FunPay account model — stores encrypted golden_key per seller."""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, String, Text, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AccountStatus(str, enum.Enum):
    active = "active"
    invalid = "invalid"


class FunPayAccount(Base):
    __tablename__ = "funpay_accounts"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    user_agent: Mapped[str] = mapped_column(Text, nullable=False)
    golden_key_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[AccountStatus] = mapped_column(Enum(AccountStatus), default=AccountStatus.active)
    last_connected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    owner = relationship("User", back_populates="funpay_accounts")
    chats = relationship("Chat", back_populates="funpay_account", lazy="noload")
    lots = relationship("Lot", back_populates="funpay_account", lazy="noload")
    settings = relationship("Setting", back_populates="funpay_account", uselist=False, lazy="selectin")
