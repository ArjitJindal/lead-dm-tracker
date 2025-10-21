from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, EmailStr

from .base import TimestampedModel


class UserCreate(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    oauth_provider: Optional[str] = None
    oauth_sub: Optional[str] = None


class UserRead(TimestampedModel):
    id: int
    email: EmailStr
    name: Optional[str]
    oauth_provider: Optional[str]
    oauth_sub: Optional[str]
    timezone: Optional[str]
    notification_email: Optional[EmailStr]
