from __future__ import annotations

from typing import Optional

from sqlalchemy import Column, String
from sqlmodel import Field, Relationship, SQLModel

from .base import TimestampMixin


class User(SQLModel, TimestampMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(sa_column=Column(String, unique=True, index=True, nullable=False))
    name: Optional[str] = Field(default=None)
    oauth_provider: Optional[str] = Field(default=None, index=True)
    oauth_sub: Optional[str] = Field(default=None, index=True)
    timezone: Optional[str] = Field(default="UTC")
    notification_email: Optional[str] = Field(default=None)

    leads: list["Lead"] = Relationship(back_populates="owner")
    tags: list["Tag"] = Relationship(back_populates="owner")
    reminders: list["Reminder"] = Relationship(back_populates="owner")
