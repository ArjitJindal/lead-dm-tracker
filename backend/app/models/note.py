from __future__ import annotations

from typing import Optional

from sqlalchemy import Column
from sqlmodel import Field, Relationship, SQLModel

from .base import TimestampMixin, UserOwnedMixin
from .types import EncryptedText


class Note(SQLModel, TimestampMixin, UserOwnedMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    lead_id: int = Field(foreign_key="lead.id", nullable=False, index=True)
    content: str = Field(sa_column=Column(EncryptedText, nullable=False))

    lead: "Lead" = Relationship(back_populates="notes")
