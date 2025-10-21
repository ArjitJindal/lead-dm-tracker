from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Iterable

from sqlmodel import Session

from ..models import Reminder, User

logger = logging.getLogger(__name__)


@dataclass
class Notification:
    user: User
    reminder: Reminder
    channel: str


class NotificationService:
    def send_notifications(self, session: Session, notifications: Iterable[Notification]) -> None:
        for notification in notifications:
            if notification.channel == "email" and notification.user.notification_email:
                logger.info(
                    "Sending email notification to %s for reminder %s",
                    notification.user.notification_email,
                    notification.reminder.id,
                )
            else:
                logger.info(
                    "Triggering browser notification for user %s reminder %s",
                    notification.user.id,
                    notification.reminder.id,
                )
            notification.reminder.is_done = True
            session.add(notification.reminder)
        session.commit()


notification_service = NotificationService()
