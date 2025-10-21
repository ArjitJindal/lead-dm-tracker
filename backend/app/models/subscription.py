from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, String
from sqlmodel import Field, SQLModel

from .base import TimestampMixin


class Subscription(SQLModel, TimestampMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", nullable=False, index=True)
    stripe_customer_id: Optional[str] = Field(
        default=None, sa_column=Column(String, index=True, unique=True)
    )
    stripe_subscription_id: Optional[str] = Field(
        default=None, sa_column=Column(String, index=True, unique=True)
    )
    status: str = Field(default="inactive")
    current_period_end: Optional[datetime] = Field(default=None)
