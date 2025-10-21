from __future__ import annotations

from typing import Optional

from sqlmodel import Session

from ..models import Activity, ActivityType


def log_activity(
    session: Session,
    *,
    user_id: Optional[int],
    lead_id: Optional[int],
    activity_type: ActivityType,
    description: str,
    metadata: Optional[str] = None,
) -> Activity:
    activity = Activity(
        user_id=user_id,
        lead_id=lead_id,
        type=activity_type,
        description=description,
        metadata=metadata,
    )
    session.add(activity)
    session.commit()
    session.refresh(activity)
    return activity
