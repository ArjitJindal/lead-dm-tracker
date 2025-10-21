from __future__ import annotations

from datetime import datetime, timezone

from sqlmodel import Session, select

from ..models import Reminder
from ..models.enums import ActivityType
from ..schemas.reminder import ReminderCreate, ReminderUpdate
from . import activity as activity_service


def create_reminder(
    session: Session,
    *,
    data: ReminderCreate,
    user_id: int,
) -> Reminder:
    reminder = Reminder(
        user_id=user_id,
        lead_id=data.lead_id,
        remind_at=data.remind_at,
        message=data.message,
        notification_channel=data.notification_channel,
    )
    session.add(reminder)
    session.commit()
    session.refresh(reminder)
    activity_service.log_activity(
        session,
        user_id=user_id,
        lead_id=data.lead_id,
        activity_type=ActivityType.reminder_created,
        description="Reminder created",
        metadata=data.message,
    )
    return reminder


def update_reminder(
    session: Session,
    *,
    reminder: Reminder,
    data: ReminderUpdate,
) -> Reminder:
    values = data.dict(exclude_unset=True)
    for field, value in values.items():
        setattr(reminder, field, value)
    session.add(reminder)
    session.commit()
    session.refresh(reminder)
    if values.get("is_done"):
        activity_service.log_activity(
            session,
            user_id=reminder.user_id,
            lead_id=reminder.lead_id,
            activity_type=ActivityType.reminder_completed,
            description="Reminder completed",
        )
    return reminder


def get_due_reminders(session: Session, *, user_id: int, day: datetime) -> list[Reminder]:
    start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    end = start.replace(hour=23, minute=59, second=59)
    reminders = session.exec(
        select(Reminder)
        .where(Reminder.user_id == user_id)
        .where(Reminder.remind_at >= start)
        .where(Reminder.remind_at <= end)
        .where(Reminder.is_done.is_(False))
    ).all()
    return reminders


def get_reminder_by_id(session: Session, *, reminder_id: int, user_id: int) -> Reminder | None:
    return session.exec(
        select(Reminder).where(Reminder.id == reminder_id, Reminder.user_id == user_id)
    ).first()
