from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlmodel import Session

from ...schemas.dashboard import DashboardMetrics
from ...services.dashboard_service import dashboard_service
from ..deps import get_current_user, get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardMetrics)
def dashboard_summary(
    session: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    metrics = dashboard_service.get_metrics(session, user_id=current_user.id)
    return metrics
