from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime
from sqlmodel import SQLModel, Field


def utcnow() -> datetime:
    return datetime.utcnow()


class TimestampMixin(SQLModel):
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), default=utcnow, nullable=False)
    )
    updated_at: datetime = Field(
        sa_column=Column(
            DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
        )
    )


class UserOwnedMixin(SQLModel):
    user_id: Optional[int] = Field(default=None, foreign_key="user.id", index=True)
