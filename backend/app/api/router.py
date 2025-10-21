from __future__ import annotations

from fastapi import APIRouter

from .routes import activity, auth, billing, dashboard, leads, reminders, settings, tags

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(leads.router)
api_router.include_router(tags.router)
api_router.include_router(reminders.router)
api_router.include_router(activity.router)
api_router.include_router(dashboard.router)
api_router.include_router(settings.router)
api_router.include_router(billing.router)
