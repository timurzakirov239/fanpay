"""SQLAlchemy declarative base and model registry."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


# Import all models so Alembic can discover them
from app.db.models.user import User  # noqa: E402, F401
from app.db.models.subscription import Subscription  # noqa: E402, F401
from app.db.models.funpay_account import FunPayAccount  # noqa: E402, F401
from app.db.models.chat import Chat  # noqa: E402, F401
from app.db.models.lot import Lot  # noqa: E402, F401
from app.db.models.message import Message  # noqa: E402, F401
from app.db.models.llm_run import LLMRun  # noqa: E402, F401
from app.db.models.setting import Setting  # noqa: E402, F401
from app.db.models.notification import Notification  # noqa: E402, F401
