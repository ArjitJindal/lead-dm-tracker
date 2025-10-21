from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ...models import Tag
from ...schemas.tag import TagCreate, TagRead, TagUpdate
from ...services.tag_service import get_or_create_tag
from ..deps import get_current_user, get_db

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("/", response_model=list[TagRead])
def list_tags(
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    tags = session.exec(select(Tag).where(Tag.user_id == current_user.id)).all()
    return tags


@router.post("/", response_model=TagRead, status_code=status.HTTP_201_CREATED)
def create_tag(
    payload: TagCreate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    tag = get_or_create_tag(session, user_id=current_user.id, data=payload)
    return tag


@router.patch("/{tag_id}", response_model=TagRead)
def update_tag(
    tag_id: int,
    payload: TagUpdate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    tag = session.exec(
        select(Tag).where(Tag.id == tag_id, Tag.user_id == current_user.id)
    ).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    for field, value in payload.dict(exclude_unset=True).items():
        setattr(tag, field, value)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    tag = session.exec(
        select(Tag).where(Tag.id == tag_id, Tag.user_id == current_user.id)
    ).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    session.delete(tag)
    session.commit()
    return
