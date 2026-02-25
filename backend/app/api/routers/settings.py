"""Settings router — per-account bot configuration."""

from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.db.models.user import User
from app.db.models.funpay_account import FunPayAccount
from app.db.models.setting import Setting

router = APIRouter(prefix="/api/settings", tags=["settings"])


# ── Schemas ───────────────────────────────────────────


class SettingsResponse(BaseModel):
    autopilot_enabled: bool
    requests_delay_sec: int
    max_reply_len: int
    tone: str | None
    forbidden_patterns: dict | None
    confidence_threshold: float

    model_config = {"from_attributes": True}


class SettingsUpdateRequest(BaseModel):
    autopilot_enabled: bool | None = None
    requests_delay_sec: int | None = None
    max_reply_len: int | None = None
    tone: str | None = None
    forbidden_patterns: dict | None = None
    confidence_threshold: float | None = None


# ── Helpers ───────────────────────────────────────────


async def _get_user_settings(user: User, db: AsyncSession) -> Setting:
    result = await db.execute(
        select(Setting)
        .join(FunPayAccount, Setting.funpay_account_id == FunPayAccount.id)
        .where(FunPayAccount.owner_user_id == user.id)
    )
    settings = result.scalar_one_or_none()
    if not settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No settings found — please connect a FunPay account first",
        )
    return settings


# ── Endpoints ─────────────────────────────────────────


@router.get("", response_model=SettingsResponse)
async def get_settings(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get bot settings for current user's FunPay account."""
    s = await _get_user_settings(user, db)
    return SettingsResponse(
        autopilot_enabled=s.autopilot_enabled,
        requests_delay_sec=s.requests_delay_sec,
        max_reply_len=s.max_reply_len,
        tone=s.tone,
        forbidden_patterns=s.forbidden_patterns,
        confidence_threshold=s.confidence_threshold,
    )


@router.put("", response_model=SettingsResponse)
async def update_settings(
    body: SettingsUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update bot settings."""
    s = await _get_user_settings(user, db)

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(s, key, value)

    await db.commit()
    await db.refresh(s)

    return SettingsResponse(
        autopilot_enabled=s.autopilot_enabled,
        requests_delay_sec=s.requests_delay_sec,
        max_reply_len=s.max_reply_len,
        tone=s.tone,
        forbidden_patterns=s.forbidden_patterns,
        confidence_threshold=s.confidence_threshold,
    )
