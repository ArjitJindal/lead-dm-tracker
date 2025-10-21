from __future__ import annotations

from typing import Optional

from pydantic import BaseModel

from ..models.enums import ActivityType
from .base import TimestampedModel


class ActivityCreate(BaseModel):
    lead_id: Optional[int] = None
    type: ActivityType
    description: str
    metadata: Optional[str] = None


class ActivityRead(TimestampedModel):
    id: int
    lead_id: Optional[int]
    type: ActivityType
    description: str
    metadata: Optional[str]
