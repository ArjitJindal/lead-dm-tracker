from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from .base import TimestampedModel


class ReminderBase(BaseModel):
    lead_id: int
    remind_at: datetime
    message: Optional[str] = None
    notification_channel: str = "browser"


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(BaseModel):
    remind_at: Optional[datetime] = None
    message: Optional[str] = None
    is_done: Optional[bool] = None
    notification_channel: Optional[str] = None


class ReminderRead(ReminderBase, TimestampedModel):
    id: int
    is_done: bool
