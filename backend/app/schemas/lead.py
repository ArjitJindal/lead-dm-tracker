from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from ..models.enums import LeadStatus, Platform
from .base import TimestampedModel
from .tag import TagRead


class LeadBase(BaseModel):
    name: str
    handle: Optional[str] = None
    platform: Platform = Platform.manual
    headline: Optional[str] = None
    location: Optional[str] = None
    status: LeadStatus = LeadStatus.new
    snippet: Optional[str] = Field(default=None, description="Encrypted summary")


class LeadCreate(LeadBase):
    initial_message: Optional[str] = None
    initial_message_direction: str = "inbound"
    initial_message_at: Optional[datetime] = None


class LeadUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[LeadStatus] = None
    headline: Optional[str] = None
    location: Optional[str] = None
    snippet: Optional[str] = None


class LeadRead(LeadBase, TimestampedModel):
    id: int
    last_message_at: Optional[datetime]
    tags: list[TagRead] = Field(default_factory=list)


class LeadListResponse(BaseModel):
    items: list[LeadRead]
    total: int


class LeadStatusSummary(BaseModel):
    status: LeadStatus
    count: int


class LeadSearchFilters(BaseModel):
    tag: Optional[str] = None
    status: Optional[LeadStatus] = None
    platform: Optional[Platform] = None
    query: Optional[str] = None
