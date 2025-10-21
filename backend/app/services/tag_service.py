from __future__ import annotations

from typing import Optional

from sqlmodel import Session, select

from ..models import Tag
from ..schemas.tag import TagCreate


def get_or_create_tag(session: Session, *, user_id: int, data: TagCreate) -> Tag:
    tag = session.exec(
        select(Tag).where(Tag.user_id == user_id, Tag.name == data.name)
    ).first()
    if tag:
        return tag
    tag = Tag(user_id=user_id, name=data.name, color=data.color, type=data.type)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


def get_tag_by_id(session: Session, *, tag_id: int, user_id: int) -> Optional[Tag]:
    return session.exec(
        select(Tag).where(Tag.id == tag_id, Tag.user_id == user_id)
    ).first()
