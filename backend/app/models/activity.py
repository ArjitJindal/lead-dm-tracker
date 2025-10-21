from __future__ import annotations

from typing import Optional

from sqlalchemy import Column, String
from sqlmodel import Field, Relationship, SQLModel

from .base import TimestampMixin, UserOwnedMixin
from .enums import ActivityType


class Activity(SQLModel, TimestampMixin, UserOwnedMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    lead_id: Optional[int] = Field(default=None, foreign_key="lead.id", index=True)
    type: ActivityType = Field(sa_column=Column(String, index=True, nullable=False))
    description: str = Field(sa_column=Column(String, nullable=False))
    metadata: Optional[str] = Field(default=None)

    lead: "Lead" = Relationship(back_populates="activities")
