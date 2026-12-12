"""CSRF: a per-session token, rendered into forms and checked on every POST."""
from __future__ import annotations

import hmac
import secrets

from fastapi import HTTPException, Request


def token_for(request: Request) -> str:
    token = request.session.get("csrf")
    if not token:
        token = request.session["csrf"] = secrets.token_urlsafe(32)
    return token


async def verify(request: Request) -> None:
    """Dependency for state-changing routes: refuse a missing or wrong token."""
    form = await request.form()
    sent = str(form.get("csrf_token", ""))
    expected = request.session.get("csrf", "")
    if not expected or not hmac.compare_digest(sent, expected):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")
