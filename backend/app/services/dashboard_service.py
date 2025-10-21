from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlmodel import Session

from ..models import Lead, Reminder
from ..schemas.dashboard import DashboardMetrics, PlatformSummary, StatusSummary


class DashboardService:
    def __init__(self) -> None:
        self._last_sync_at: datetime | None = None

    def set_last_sync(self, when: datetime | None) -> None:
        self._last_sync_at = when

    def get_metrics(self, session: Session, *, user_id: int) -> DashboardMetrics:
        total = session.exec(select(func.count()).select_from(Lead).where(Lead.user_id == user_id)).one()
        status_breakdown = session.exec(
            select(Lead.status, func.count())
            .where(Lead.user_id == user_id)
            .group_by(Lead.status)
        ).all()
        platform_breakdown = session.exec(
            select(Lead.platform, func.count())
            .where(Lead.user_id == user_id)
            .group_by(Lead.platform)
        ).all()
        today = datetime.now(tz=timezone.utc)
        reminder_count = session.exec(
            select(func.count())
            .select_from(Reminder)
            .where(Reminder.user_id == user_id)
            .where(Reminder.is_done.is_(False))
            .where(Reminder.remind_at <= today.replace(hour=23, minute=59, second=59))
            .where(Reminder.remind_at >= today.replace(hour=0, minute=0, second=0))
        ).one()
        return DashboardMetrics(
            total_leads=total,
            status_breakdown=[
                StatusSummary(status=status, count=count) for status, count in status_breakdown
            ],
            platform_breakdown=[
                PlatformSummary(platform=platform, count=count)
                for platform, count in platform_breakdown
            ],
            reminders_due_today=reminder_count,
            last_sync_at=self._last_sync_at,
        )


dashboard_service = DashboardService()
