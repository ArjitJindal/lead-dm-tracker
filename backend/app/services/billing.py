from __future__ import annotations

import logging
from typing import Optional

from fastapi import HTTPException

from ..models import Subscription
from ..db.session import get_session

logger = logging.getLogger(__name__)


class BillingService:
    def __init__(self) -> None:
        self._stripe_mock = {}

    def create_checkout_session(self, user_id: int) -> str:
        session_id = f"cs_test_{user_id}"
        logger.info("Mock Stripe checkout session created for user %s", user_id)
        return session_id

    def update_subscription(self, user_id: int, status: str) -> Subscription:
        with get_session() as session:
            from sqlmodel import select

            subscription = session.exec(
                select(Subscription).where(Subscription.user_id == user_id)
            ).first()
            if not subscription:
                subscription = Subscription(user_id=user_id)
            subscription.status = status
            session.add(subscription)
            session.commit()
            session.refresh(subscription)
            return subscription


billing_service = BillingService()
