from __future__ import annotations

from sqlalchemy.types import TypeDecorator, VARCHAR

from ..core.security import encryption_service


class EncryptedText(TypeDecorator):
    """SQLAlchemy type that transparently encrypts/decrypts text fields."""

    impl = VARCHAR
    cache_ok = True

    def process_bind_param(self, value, dialect):  # type: ignore[override]
        if value in (None, ""):
            return None
        return encryption_service.encrypt(value)

    def process_result_value(self, value, dialect):  # type: ignore[override]
        if value in (None, ""):
            return None
        return encryption_service.decrypt(value)
