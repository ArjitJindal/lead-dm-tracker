from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ORMModel(BaseModel):
    class Config:
        orm_mode = True


class TimestampedModel(ORMModel):
    created_at: datetime
    updated_at: datetime


class PaginatedResponse(ORMModel):
    items: list
    total: int
    page: int
    size: int


class MessageResponse(ORMModel):
    message: str


class FilterQuery(BaseModel):
    search: Optional[str] = None
    tag: Optional[str] = None
    status: Optional[str] = None
    platform: Optional[str] = None
    sort: Optional[str] = None
    page: int = 1
    size: int = 50
