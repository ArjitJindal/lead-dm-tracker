from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from ...models import DMMessage, Lead, Tag
from ...schemas.dm import DMCreate, DMRead
from ...schemas.lead import LeadCreate, LeadRead, LeadUpdate
from ...schemas.note import NoteCreate, NoteRead
from ...schemas.tag import TagCreate, TagRead
from ...schemas.reminder import ReminderCreate, ReminderRead
from ...schemas.activity import ActivityRead
from ...services import lead_service, reminder_service
from ...services.activity import log_activity
from ...models.enums import ActivityType
from ...models.note import Note
from ...models.reminder import Reminder
from ..deps import get_current_user, get_db

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("/", response_model=LeadRead, status_code=status.HTTP_201_CREATED)
def create_lead(
    payload: LeadCreate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.create_lead(session, user_id=current_user.id, data=payload)
    return lead


@router.get("/", response_model=list[LeadRead])
def list_leads(
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    tag: Optional[str] = Query(default=None),
    platform: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    status_enum = None
    platform_enum = None
    from ...models.enums import LeadStatus, Platform

    if status_filter:
        try:
            status_enum = LeadStatus(status_filter)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status filter")
    if platform:
        try:
            platform_enum = Platform(platform)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid platform filter")
    leads, _ = lead_service.list_leads(
        session,
        user_id=current_user.id,
        search=search,
        status=status_enum,
        tag=tag,
        platform=platform_enum,
        limit=limit,
        offset=offset,
    )
    return leads


@router.get("/{lead_id}", response_model=LeadRead)
def get_lead(
    lead_id: int,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.patch("/{lead_id}", response_model=LeadRead)
def update_lead_endpoint(
    lead_id: int,
    payload: LeadUpdate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead = lead_service.update_lead(session, lead=lead, data=payload)
    return lead


@router.post("/{lead_id}/dms", response_model=DMRead, status_code=status.HTTP_201_CREATED)
def add_message(
    lead_id: int,
    payload: DMCreate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    message = lead_service.record_message(
        session,
        lead=lead,
        sender=payload.sender,
        body=payload.body,
        sent_at=payload.sent_at,
        direction=payload.direction,
        external_id=payload.external_id,
    )
    return message


@router.get("/{lead_id}/timeline", response_model=list[DMRead])
def get_timeline(
    lead_id: int,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    messages = session.exec(
        select(DMMessage).where(DMMessage.lead_id == lead.id).order_by(DMMessage.sent_at)
    ).all()
    return messages


@router.post("/{lead_id}/tags", response_model=LeadRead)
def add_tags(
    lead_id: int,
    payload: list[TagCreate],
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    names = [tag.name for tag in payload]
    lead = lead_service.attach_tags(session, lead=lead, tag_names=names, user_id=current_user.id)
    return lead


@router.delete("/{lead_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_tag(
    lead_id: int,
    tag_id: int,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    tag = session.exec(
        select(Tag).where(Tag.id == tag_id, Tag.user_id == current_user.id)
    ).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    lead_service.detach_tag(session, lead=lead, tag=tag)
    return


@router.post("/{lead_id}/notes", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def add_note(
    lead_id: int,
    payload: NoteCreate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    note = Note(user_id=current_user.id, lead_id=lead.id, content=payload.content)
    session.add(note)
    session.commit()
    session.refresh(note)
    log_activity(
        session,
        user_id=current_user.id,
        lead_id=lead.id,
        activity_type=ActivityType.note_added,
        description="Note added",
        metadata=payload.content[:255],
    )
    return note


@router.get("/{lead_id}/notes", response_model=list[NoteRead])
def list_notes(
    lead_id: int,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    notes = session.exec(
        select(Note).where(Note.lead_id == lead.id).order_by(Note.created_at.desc())
    ).all()
    return notes


@router.post("/{lead_id}/reminders", response_model=ReminderRead, status_code=status.HTTP_201_CREATED)
def create_reminder_endpoint(
    lead_id: int,
    payload: ReminderCreate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if payload.lead_id != lead_id:
        raise HTTPException(status_code=400, detail="Mismatched lead ID")
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    reminder = reminder_service.create_reminder(
        session, data=payload, user_id=current_user.id
    )
    return reminder


@router.get("/{lead_id}/activity", response_model=list[ActivityRead])
def lead_activity(
    lead_id: int,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = lead_service.get_lead_by_id(session, lead_id=lead_id, user_id=current_user.id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    from ...models import Activity

    activities = session.exec(
        select(Activity)
        .where(Activity.lead_id == lead.id)
        .order_by(Activity.created_at.desc())
    ).all()
    return activities
