"""Auth router — register, login, logout, me."""

from pydantic import BaseModel, EmailStr
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.core.security import hash_password, verify_password, create_access_token
from app.db.models.user import User, UserRole
from app.db.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus

router = APIRouter(prefix="/api/auth", tags=["auth"])


# ── Schemas ───────────────────────────────────────────


class RegisterRequest(BaseModel):
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    role: str
    created_at: str

    model_config = {"from_attributes": True}


# ── Endpoints ─────────────────────────────────────────


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Self-service registration — creates seller account with basic subscription."""
    exists = await db.execute(select(User).where(User.email == body.email))
    if exists.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        role=UserRole.seller,
    )
    db.add(user)
    await db.flush()

    # Create default subscription
    sub = Subscription(user_id=user.id, plan=SubscriptionPlan.basic, status=SubscriptionStatus.active)
    db.add(sub)
    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=str(user.id), email=user.email, role=user.role.value, created_at=user.created_at.isoformat()
    )


@router.post("/login")
async def login(body: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    """Login and set JWT in httpOnly cookie."""
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(subject=str(user.id), extra={"role": user.role.value})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24,  # 24h
    )
    return {"message": "Logged in", "role": user.role.value}


@router.post("/logout")
async def logout(response: Response):
    """Clear JWT cookie."""
    response.delete_cookie("access_token")
    return {"message": "Logged out"}


@router.get("/me", response_model=UserResponse)
async def me(user: User = Depends(get_current_user)):
    """Get current authenticated user."""
    return UserResponse(
        id=str(user.id), email=user.email, role=user.role.value, created_at=user.created_at.isoformat()
    )
