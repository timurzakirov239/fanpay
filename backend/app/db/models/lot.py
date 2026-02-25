"""Lot model — FunPay product listing."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, String, Text, Numeric, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Lot(Base):
    __tablename__ = "lots"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    funpay_lot_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    funpay_account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("funpay_accounts.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    raw_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    funpay_account = relationship("FunPayAccount", back_populates="lots")
