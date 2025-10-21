from __future__ import annotations

import base64
import logging
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken

from .config import settings

logger = logging.getLogger(__name__)


class EncryptionService:
    """Small helper around Fernet encryption for at-rest secrets."""

    def __init__(self, key: Optional[str] = None) -> None:
        self._key = key or settings.encryption_key or self._generate_key()
        if isinstance(self._key, str):
            self._key = self._key.encode()
        self._fernet = Fernet(self._key)

    @staticmethod
    def _generate_key() -> bytes:
        key = Fernet.generate_key()
        logger.warning(
            "No ENCRYPTION_KEY configured. Generating ephemeral key; data will not "
            "persist across restarts."
        )
        return key

    def encrypt(self, value: str | bytes | None) -> Optional[str]:
        if value in (None, ""):
            return None
        if isinstance(value, str):
            value = value.encode()
        token = self._fernet.encrypt(value)
        return base64.urlsafe_b64encode(token).decode()

    def decrypt(self, value: str | bytes | None) -> Optional[str]:
        if value in (None, ""):
            return None
        if isinstance(value, str):
            value = value.encode()
        try:
            token = base64.urlsafe_b64decode(value)
            return self._fernet.decrypt(token).decode()
        except (InvalidToken, ValueError) as exc:
            logger.error("Failed to decrypt value: %s", exc)
            return None


encryption_service = EncryptionService()
