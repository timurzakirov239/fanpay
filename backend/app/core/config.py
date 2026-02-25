"""Application configuration via environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Database ────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://funpay:funpay_secret@localhost:5432/funpay_ai"

    # ── JWT ─────────────────────────────────────────────────
    JWT_SECRET: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24 hours

    # ── Encryption ──────────────────────────────────────────
    ENCRYPTION_KEY: str = "change-me"

    # ── GigaChat ────────────────────────────────────────────
    GIGACHAT_API_KEY: str = ""
    GIGACHAT_MODEL: str = "GigaChat"

    # ── Embeddings ──────────────────────────────────────────
    EMBEDDINGS_PROVIDER: str = "mock"  # mock | local
    EMBEDDINGS_DIM: int = 384

    # ── Logging ─────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
