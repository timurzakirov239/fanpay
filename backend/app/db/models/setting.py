"""Bot settings per FunPay account."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, String, Text, Boolean, Integer, Float, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Setting(Base):
    __tablename__ = "settings"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    funpay_account_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("funpay_accounts.id", ondelete="CASCADE"), unique=True
    )
    autopilot_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    requests_delay_sec: Mapped[int] = mapped_column(Integer, default=4)
    max_reply_len: Mapped[int] = mapped_column(Integer, default=600)
    tone: Mapped[str | None] = mapped_column(Text, nullable=True, default="friendly")
    forbidden_patterns: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    confidence_threshold: Mapped[float] = mapped_column(Float, default=0.7)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    funpay_account = relationship("FunPayAccount", back_populates="settings")
