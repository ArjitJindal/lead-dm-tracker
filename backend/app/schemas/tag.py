from __future__ import annotations

from typing import Optional

from pydantic import BaseModel

from ..models.enums import LeadTagType
from .base import ORMModel, TimestampedModel


class TagBase(BaseModel):
    name: str
    color: Optional[str] = None
    type: LeadTagType = LeadTagType.custom


class TagCreate(TagBase):
    pass


class TagRead(TagBase, TimestampedModel):
    id: int


class TagUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None
