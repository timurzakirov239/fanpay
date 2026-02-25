"""Fernet encryption for sensitive data (golden_key, etc.)."""

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings


def _get_fernet() -> Fernet:
    key = settings.ENCRYPTION_KEY.encode() if isinstance(settings.ENCRYPTION_KEY, str) else settings.ENCRYPTION_KEY
    return Fernet(key)


def encrypt_value(plain_text: str) -> str:
    """Encrypt a string value and return base64-encoded ciphertext."""
    return _get_fernet().encrypt(plain_text.encode()).decode()


def decrypt_value(cipher_text: str) -> str:
    """Decrypt a base64-encoded ciphertext and return plain string."""
    try:
        return _get_fernet().decrypt(cipher_text.encode()).decode()
    except InvalidToken as exc:
        raise ValueError("Failed to decrypt value — invalid encryption key or corrupted data") from exc
