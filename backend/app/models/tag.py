from __future__ import annotations

from typing import Optional

from sqlalchemy import Column, String
from sqlmodel import Field, Relationship, SQLModel

from .base import TimestampMixin, UserOwnedMixin
from .enums import LeadTagType


class LeadTagLink(SQLModel, table=True):
    lead_id: Optional[int] = Field(default=None, foreign_key="lead.id", primary_key=True)
    tag_id: Optional[int] = Field(default=None, foreign_key="tag.id", primary_key=True)


class Tag(SQLModel, TimestampMixin, UserOwnedMixin, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(sa_column=Column(String, index=True, nullable=False))
    color: Optional[str] = Field(default=None)
    type: LeadTagType = Field(default=LeadTagType.custom)

    owner: "User" = Relationship(back_populates="tags")
    leads: list["Lead"] = Relationship(back_populates="tags", link_model=LeadTagLink)
