from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from ...models import Activity
from ...schemas.activity import ActivityRead
from ..deps import get_current_user, get_db

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("/recent", response_model=list[ActivityRead])
def recent_activity(
    limit: int = 20,
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    activities = session.exec(
        select(Activity)
        .where(Activity.user_id == current_user.id)
        .order_by(Activity.created_at.desc())
        .limit(limit)
    ).all()
    return activities
