from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, String
from sqlmodel import Field, Relationship, SQLModel

from .base import TimestampMixin
from .types import EncryptedText


class DMMessage(SQLModel, TimestampMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    lead_id: int = Field(foreign_key="lead.id", nullable=False, index=True)
    sender: str = Field(default="lead", index=True)
    body: str = Field(sa_column=Column(EncryptedText, nullable=False))
    sent_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
    external_id: Optional[str] = Field(default=None, index=True)
    direction: str = Field(default="inbound")

    lead: "Lead" = Relationship(back_populates="messages")
