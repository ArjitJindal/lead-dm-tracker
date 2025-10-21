from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from ...services import oauth as oauth_service
from ...schemas.user import UserRead
from ..deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me", response_model=UserRead)
def get_me(current_user=Depends(get_current_user)):
    return current_user


@router.get("/login/{provider}")
async def oauth_login(request: Request, provider: str):
    return await oauth_service.oauth_login(request, provider)


@router.get("/callback/{provider}")
async def auth_callback(request: Request, provider: str):
    user = await oauth_service.oauth_callback(request, provider)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication failed")
    response = RedirectResponse(url="/")
    return response
