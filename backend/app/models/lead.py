from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String
from sqlmodel import Field, Relationship, SQLModel

from .base import TimestampMixin, UserOwnedMixin
from .enums import LeadStatus, Platform
from .tag import LeadTagLink
from .types import EncryptedText


class Lead(SQLModel, TimestampMixin, UserOwnedMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(sa_column=Column(String, index=True, nullable=False))
    handle: Optional[str] = Field(default=None, index=True)
    platform: Platform = Field(default=Platform.manual, index=True)
    last_message_at: Optional[datetime] = Field(default=None, index=True)
    status: LeadStatus = Field(default=LeadStatus.new, index=True)
    headline: Optional[str] = Field(default=None)
    location: Optional[str] = Field(default=None)
    snippet: Optional[str] = Field(sa_column=Column(EncryptedText, nullable=True))

    owner: "User" = Relationship(back_populates="leads")
    messages: list["DMMessage"] = Relationship(back_populates="lead")
    notes: list["Note"] = Relationship(back_populates="lead")
    reminders: list["Reminder"] = Relationship(back_populates="lead")
    activities: list["Activity"] = Relationship(back_populates="lead")
    tags: list["Tag"] = Relationship(back_populates="leads", link_model=LeadTagLink)


from .activity import Activity  # noqa: E402  circular import guard
from .dm import DMMessage  # noqa: E402
from .note import Note  # noqa: E402
from .reminder import Reminder  # noqa: E402
from .tag import Tag  # noqa: E402
from .user import User  # noqa: E402
