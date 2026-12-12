"""Sign in, sign out, and the guard every admin console page uses."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app import csrf, users


class NotSignedIn(Exception):
    pass


class NotAllowed(Exception):
    """A signed-in user reached an Admin-only screen."""


def current_user(request: Request):
    """Dependency: the signed-in, still-active user, else send them to sign in.

    The user is re-read from the database on every request, so deactivation
    takes effect immediately.
    """
    user_id = request.session.get("user_id")
    user = users.get_user(request.app.state.db_path, user_id) if user_id else None
    if user is None or not user["active"]:
        request.session.clear()
        raise NotSignedIn
    return user


def require_admin(user=Depends(current_user)):
    """Dependency for Admin-only actions."""
    if user["role"] != "admin":
        raise NotAllowed
    return user


router = APIRouter()


def _templates(request: Request):
    return request.app.state.templates


def _login_page(request: Request, status: int = 200, error: str | None = None):
    return _templates(request).TemplateResponse(
        request, "auth/login.html",
        {"title": "Sign in", "csrf_token": csrf.token_for(request), "error": error},
        status_code=status)


@router.get("/login")
def login_form(request: Request):
    return _login_page(request)


@router.post("/login", dependencies=[Depends(csrf.verify)])
def login(request: Request, email: str = Form(""), password: str = Form("")):
    user = users.authenticate(request.app.state.db_path, email, password)
    if user is None:
        return _login_page(request, 400, "Email or password is wrong.")
    request.session.clear()  # new session on sign-in
    request.session["user_id"] = user["id"]
    return RedirectResponse("/admin/dashboard", status_code=303)


@router.post("/logout", dependencies=[Depends(csrf.verify)])
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
