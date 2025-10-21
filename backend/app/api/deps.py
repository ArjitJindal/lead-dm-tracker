from __future__ import annotations

from typing import Generator

from fastapi import Depends, HTTPException, status
from sqlmodel import Session, select

from ..db.session import get_session
from ..models import User


def get_db() -> Generator[Session, None, None]:
    with get_session() as session:
        yield session


def get_current_user(session: Session = Depends(get_db)) -> User:
    user = session.exec(select(User).order_by(User.id)).first()
    if not user:
        user = User(email="founder@example.com", name="Indie Creator")
        session.add(user)
        session.commit()
        session.refresh(user)
    return user
