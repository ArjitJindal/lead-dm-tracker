from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from ...schemas.reminder import ReminderRead, ReminderUpdate
from ...services import reminder_service
from ...services.notification_service import Notification, notification_service
from ..deps import get_current_user, get_db

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.get("/today", response_model=list[ReminderRead])
def get_today_reminders(
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    today = datetime.now(tz=timezone.utc)
    reminders = reminder_service.get_due_reminders(
        session, user_id=current_user.id, day=today
    )
    return reminders


@router.patch("/{reminder_id}", response_model=ReminderRead)
def update_reminder(
    reminder_id: int,
    payload: ReminderUpdate,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    reminder = reminder_service.get_reminder_by_id(
        session, reminder_id=reminder_id, user_id=current_user.id
    )
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    reminder = reminder_service.update_reminder(session, reminder=reminder, data=payload)
    return reminder


@router.post("/{reminder_id}/notify", response_model=ReminderRead)
def trigger_notification(
    reminder_id: int,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    reminder = reminder_service.get_reminder_by_id(
        session, reminder_id=reminder_id, user_id=current_user.id
    )
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    notification_service.send_notifications(
        session,
        notifications=[
            Notification(
                user=current_user,
                reminder=reminder,
                channel=reminder.notification_channel,
            )
        ],
    )
    session.refresh(reminder)
    return reminder
