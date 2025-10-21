from __future__ import annotations

from fastapi import APIRouter, Depends

from ...services.billing import billing_service
from ..deps import get_current_user

router = APIRouter(prefix="/billing", tags=["billing"])


@router.post("/checkout")
def create_checkout_session(current_user=Depends(get_current_user)):
    session_id = billing_service.create_checkout_session(current_user.id)
    return {"checkout_session_id": session_id}


@router.post("/webhook")
def stripe_webhook(event_type: str, user_id: int):
    subscription = billing_service.update_subscription(user_id=user_id, status=event_type)
    return {"status": subscription.status}
