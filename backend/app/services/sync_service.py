from __future__ import annotations

import logging
from datetime import datetime
from typing import Iterable

from sqlmodel import Session, select

from ..models import Lead, Platform
from ..schemas.dm import DMCreate
from ..schemas.lead import LeadCreate
from . import lead_service

logger = logging.getLogger(__name__)


class DMSourceAdapter:
    """Adapter interface for DM ingestion from various platforms."""

    platform: Platform

    def fetch_new_messages(self, user_id: int) -> Iterable[tuple[LeadCreate, DMCreate]]:
        raise NotImplementedError


class ManualDMAdapter(DMSourceAdapter):
    platform = Platform.manual

    def fetch_new_messages(self, user_id: int) -> Iterable[tuple[LeadCreate, DMCreate]]:
        return []


class SyncService:
    def __init__(self) -> None:
        self._adapters: list[DMSourceAdapter] = [ManualDMAdapter()]
        self._last_run: datetime | None = None

    def register_adapter(self, adapter: DMSourceAdapter) -> None:
        self._adapters.append(adapter)

    @property
    def last_run(self) -> datetime | None:
        return self._last_run

    def sync(self, session: Session, *, user_id: int) -> None:
        logger.info("Starting DM sync for user %s", user_id)
        for adapter in self._adapters:
            for lead_data, message in adapter.fetch_new_messages(user_id):
                lead = session.exec(
                    select(Lead).where(
                        Lead.user_id == user_id,
                        Lead.handle == lead_data.handle,
                        Lead.platform == adapter.platform,
                    )
                ).first()
                if not lead:
                    lead_data.platform = adapter.platform
                    lead = lead_service.create_lead(session, user_id=user_id, data=lead_data)
                lead_service.record_message(
                    session,
                    lead=lead,
                    sender=message.sender,
                    body=message.body,
                    sent_at=message.sent_at,
                    direction=message.direction,
                    external_id=message.external_id,
                )
        self._last_run = datetime.utcnow()
        logger.info("Finished DM sync for user %s", user_id)


default_sync_service = SyncService()
