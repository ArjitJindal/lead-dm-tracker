from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from sqlmodel import Session

from ...models import User
from ..deps import get_current_user, get_db

router = APIRouter(prefix="/settings", tags=["settings"])


class SettingsUpdate(BaseModel):
    notification_email: Optional[EmailStr] = None
    timezone: Optional[str] = None


@router.get("/profile", response_model=SettingsUpdate)
def get_settings(
    current_user: User = Depends(get_current_user),
):
    return SettingsUpdate(
        notification_email=current_user.notification_email,
        timezone=current_user.timezone,
    )


@router.patch("/profile", response_model=SettingsUpdate)
def update_settings(
    payload: SettingsUpdate,
    session: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    values = payload.dict(exclude_unset=True)
    for field, value in values.items():
        setattr(current_user, field, value)
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return SettingsUpdate(
        notification_email=current_user.notification_email,
        timezone=current_user.timezone,
    )
