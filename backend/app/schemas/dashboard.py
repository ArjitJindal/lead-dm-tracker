from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from ..models.enums import LeadStatus, Platform


class StatusSummary(BaseModel):
    status: LeadStatus
    count: int


class PlatformSummary(BaseModel):
    platform: Platform
    count: int


class DashboardMetrics(BaseModel):
    total_leads: int
    status_breakdown: list[StatusSummary]
    platform_breakdown: list[PlatformSummary]
    reminders_due_today: int
    last_sync_at: datetime | None
