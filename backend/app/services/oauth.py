from __future__ import annotations

import logging

from authlib.integrations.starlette_client import OAuth
from fastapi import HTTPException
from starlette.requests import Request

from ..core.config import settings
from ..db.session import get_session
from ..models import User

logger = logging.getLogger(__name__)

oauth = OAuth()
if settings.oauth_google_client_id and settings.oauth_google_client_secret:
    oauth.register(
        name="google",
        client_id=settings.oauth_google_client_id,
        client_secret=settings.oauth_google_client_secret,
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


async def oauth_login(request: Request, provider: str):
    if provider not in oauth:
        raise HTTPException(status_code=400, detail="OAuth provider not configured")
    redirect_uri = request.url_for("auth_callback", provider=provider)
    return await oauth[provider].authorize_redirect(request, redirect_uri)


async def oauth_callback(request: Request, provider: str) -> User:
    if provider not in oauth:
        raise HTTPException(status_code=400, detail="OAuth provider not configured")
    token = await oauth[provider].authorize_access_token(request)
    userinfo = token.get("userinfo")
    if not userinfo:
        raise HTTPException(status_code=400, detail="Invalid OAuth response")
    email = userinfo.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Email scope required")
    with get_session() as session:
        from sqlmodel import select

        existing = session.exec(select(User).where(User.email == email)).first()
        if existing:
            return existing
        user = User(
            email=email,
            name=userinfo.get("name"),
            oauth_provider=provider,
            oauth_sub=userinfo.get("sub"),
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
