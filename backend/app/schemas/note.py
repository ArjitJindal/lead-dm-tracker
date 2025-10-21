from __future__ import annotations

from pydantic import BaseModel

from .base import TimestampedModel


class NoteCreate(BaseModel):
    content: str


class NoteRead(TimestampedModel):
    id: int
    lead_id: int
    content: str
