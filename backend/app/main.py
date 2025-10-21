from __future__ import annotations

import logging
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.router import api_router
from .core.config import settings
from .db.session import init_db, get_session
from .services.dashboard_service import dashboard_service
from .services.sync_service import default_sync_service

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI(title=settings.app_name, version=settings.version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_prefix)

scheduler = BackgroundScheduler()


@app.on_event("startup")
def startup() -> None:
    init_db()
    scheduler.start()
    scheduler.add_job(sync_inboxes, "interval", minutes=settings.sync_interval_minutes)
    logger.info("Application started")


@app.on_event("shutdown")
def shutdown() -> None:
    scheduler.shutdown()
    logger.info("Application shutdown")


def sync_inboxes() -> None:
    with get_session() as session:
        from sqlmodel import select

        from .models import User

        users = session.exec(select(User)).all()
        for user in users:
            default_sync_service.sync(session, user_id=user.id)
        dashboard_service.set_last_sync(datetime.utcnow())
    logger.info("Completed background DM sync")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Lead DM Tracker API"}
