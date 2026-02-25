"""FunPay account management router."""

from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.core.crypto import encrypt_value, decrypt_value
from app.db.models.user import User
from app.db.models.funpay_account import FunPayAccount, AccountStatus
from app.db.models.setting import Setting

router = APIRouter(prefix="/api/funpay", tags=["funpay"])


# ── Schemas ───────────────────────────────────────────


class AccountCreateRequest(BaseModel):
    golden_key: str
    user_agent: str


class AccountResponse(BaseModel):
    id: str
    username: str | None
    user_agent: str
    status: str
    last_connected_at: str | None
    created_at: str

    model_config = {"from_attributes": True}


# ── Endpoints ─────────────────────────────────────────


@router.post("/account", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_or_update_account(
    body: AccountCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create or update FunPay account with encrypted golden_key."""
    result = await db.execute(
        select(FunPayAccount).where(FunPayAccount.owner_user_id == user.id)
    )
    account = result.scalar_one_or_none()

    encrypted_key = encrypt_value(body.golden_key)

    if account:
        account.golden_key_encrypted = encrypted_key
        account.user_agent = body.user_agent
        account.status = AccountStatus.active
    else:
        account = FunPayAccount(
            owner_user_id=user.id,
            golden_key_encrypted=encrypted_key,
            user_agent=body.user_agent,
            status=AccountStatus.active,
        )
        db.add(account)
        await db.flush()

        # Create default settings for the account
        default_settings = Setting(funpay_account_id=account.id)
        db.add(default_settings)

    await db.commit()
    await db.refresh(account)

    return AccountResponse(
        id=str(account.id),
        username=account.username,
        user_agent=account.user_agent,
        status=account.status.value,
        last_connected_at=account.last_connected_at.isoformat() if account.last_connected_at else None,
        created_at=account.created_at.isoformat(),
    )


@router.get("/account", response_model=AccountResponse | None)
async def get_account(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get current user's FunPay account (without golden_key)."""
    result = await db.execute(
        select(FunPayAccount).where(FunPayAccount.owner_user_id == user.id)
    )
    account = result.scalar_one_or_none()
    if not account:
        return None

    return AccountResponse(
        id=str(account.id),
        username=account.username,
        user_agent=account.user_agent,
        status=account.status.value,
        last_connected_at=account.last_connected_at.isoformat() if account.last_connected_at else None,
        created_at=account.created_at.isoformat(),
    )


@router.post("/test-connection")
async def test_connection(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Test FunPay connection using stored golden_key."""
    result = await db.execute(
        select(FunPayAccount).where(FunPayAccount.owner_user_id == user.id)
    )
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No FunPay account configured")

    # TODO: Actually test connection with FunPayAPI
    # golden_key = decrypt_value(account.golden_key_encrypted)
    # try:
    #     acc = Account(golden_key, user_agent=account.user_agent).get()
    #     account.username = acc.username
    #     account.last_connected_at = datetime.now(timezone.utc)
    #     await db.commit()
    #     return {"status": "ok", "username": acc.username}
    # except Exception as e:
    #     account.status = AccountStatus.invalid
    #     await db.commit()
    #     raise HTTPException(status_code=400, detail=str(e))

    return {"status": "ok", "message": "Connection test stub — FunPayAPI not yet integrated"}
