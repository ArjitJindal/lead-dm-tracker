from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from .base import TimestampedModel


class DMCreate(BaseModel):
    sender: str
    body: str
    sent_at: datetime
    direction: str = "inbound"
    external_id: str | None = None


class DMRead(TimestampedModel):
    id: int
    lead_id: int
    sender: str
    body: str
    sent_at: datetime
    direction: str
    external_id: str | None
