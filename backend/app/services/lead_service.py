from __future__ import annotations

from datetime import datetime
from typing import Iterable, Optional

from sqlalchemy import delete, func
from sqlmodel import Session, select

from ..models import ActivityType, DMMessage, Lead, LeadStatus, Platform, Tag
from ..models.tag import LeadTagLink
from ..schemas.lead import LeadCreate, LeadUpdate
from ..schemas.tag import TagCreate
from . import activity as activity_service
from .tag_service import get_or_create_tag


def create_lead(
    session: Session,
    *,
    user_id: int,
    data: LeadCreate,
) -> Lead:
    lead = Lead(
        user_id=user_id,
        name=data.name,
        handle=data.handle,
        platform=data.platform,
        status=data.status,
        headline=data.headline,
        location=data.location,
        snippet=data.snippet,
    )
    if data.initial_message:
        sent_at = data.initial_message_at or datetime.utcnow()
        message = DMMessage(
            lead=lead,
            sender="lead" if data.initial_message_direction == "inbound" else "me",
            direction=data.initial_message_direction,
            body=data.initial_message,
            sent_at=sent_at,
        )
        lead.messages.append(message)
        lead.last_message_at = sent_at
    session.add(lead)
    session.commit()
    session.refresh(lead)
    activity_service.log_activity(
        session,
        user_id=user_id,
        lead_id=lead.id,
        activity_type=ActivityType.dm_received if data.initial_message else ActivityType.status_changed,
        description="Lead created",
        metadata=data.initial_message,
    )
    return lead


def update_lead(
    session: Session,
    *,
    lead: Lead,
    data: LeadUpdate,
) -> Lead:
    original_status = lead.status
    for field, value in data.dict(exclude_unset=True).items():
        setattr(lead, field, value)
    session.add(lead)
    session.commit()
    session.refresh(lead)
    if data.status and data.status != original_status:
        activity_service.log_activity(
            session,
            user_id=lead.user_id,
            lead_id=lead.id,
            activity_type=ActivityType.status_changed,
            description=f"Status updated to {data.status.value}",
        )
    return lead


def attach_tags(
    session: Session,
    *,
    lead: Lead,
    tag_names: Iterable[str],
    user_id: int,
) -> Lead:
    for tag_name in tag_names:
        tag = get_or_create_tag(session, user_id=user_id, data=TagCreate(name=tag_name))
        link_exists = session.exec(
            select(LeadTagLink).where(
                LeadTagLink.lead_id == lead.id, LeadTagLink.tag_id == tag.id
            )
        ).first()
        if not link_exists:
            session.add(LeadTagLink(lead_id=lead.id, tag_id=tag.id))
            activity_service.log_activity(
                session,
                user_id=user_id,
                lead_id=lead.id,
                activity_type=ActivityType.tag_added,
                description=f"Tag '{tag.name}' added",
            )
    session.commit()
    session.refresh(lead)
    return lead


def detach_tag(session: Session, *, lead: Lead, tag: Tag) -> None:
    session.exec(
        delete(LeadTagLink).where(
            LeadTagLink.lead_id == lead.id, LeadTagLink.tag_id == tag.id
        )
    )
    session.commit()


def record_message(
    session: Session,
    *,
    lead: Lead,
    sender: str,
    body: str,
    sent_at: datetime,
    direction: str,
    external_id: Optional[str] = None,
) -> DMMessage:
    message = DMMessage(
        lead_id=lead.id,
        sender=sender,
        body=body,
        sent_at=sent_at,
        direction=direction,
        external_id=external_id,
    )
    session.add(message)
    lead.last_message_at = sent_at
    session.add(lead)
    session.commit()
    session.refresh(message)
    activity_type = (
        ActivityType.dm_received if direction == "inbound" else ActivityType.dm_sent
    )
    activity_service.log_activity(
        session,
        user_id=lead.user_id,
        lead_id=lead.id,
        activity_type=activity_type,
        description=f"DM {direction.replace('_', ' ')}",
        metadata=body[:255],
    )
    return message


def get_lead_by_id(session: Session, *, lead_id: int, user_id: int) -> Lead | None:
    return session.exec(
        select(Lead).where(Lead.id == lead_id, Lead.user_id == user_id)
    ).first()


def list_leads(
    session: Session,
    *,
    user_id: int,
    search: Optional[str] = None,
    status: Optional[LeadStatus] = None,
    tag: Optional[str] = None,
    platform: Optional[Platform] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Lead], int]:
    filters = [Lead.user_id == user_id]
    if status:
        filters.append(Lead.status == status)
    if platform:
        filters.append(Lead.platform == platform)
    query = select(Lead).where(*filters)
    if search:
        like = f"%{search.lower()}%"
        query = query.where(
            func.lower(Lead.name).like(like) | func.lower(Lead.handle).like(like)
        )
    if tag:
        query = query.join(Lead.tags).where(func.lower(Tag.name).like(f"%{tag.lower()}%"))
    total = len(session.exec(query).unique().all())
    leads = (
        session.exec(
            query.order_by(Lead.last_message_at.desc()).offset(offset).limit(limit)
        )
        .unique()
        .all()
    )
    return leads, total
