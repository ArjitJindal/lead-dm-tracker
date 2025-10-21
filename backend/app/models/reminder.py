from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime
from sqlmodel import Field, Relationship, SQLModel

from .base import TimestampMixin, UserOwnedMixin
from .types import EncryptedText


class Reminder(SQLModel, TimestampMixin, UserOwnedMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    lead_id: int = Field(foreign_key="lead.id", nullable=False, index=True)
    remind_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
    message: str = Field(sa_column=Column(EncryptedText, nullable=True))
    is_done: bool = Field(sa_column=Column(Boolean, default=False, nullable=False))
    notification_channel: str = Field(default="browser")

    lead: "Lead" = Relationship(back_populates="reminders")
    owner: "User" = Relationship(back_populates="reminders")
