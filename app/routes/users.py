"""Admin console: user management (Admin only)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app import csrf, users
from app.routes.auth import current_user, require_admin

router = APIRouter(prefix="/admin/users", dependencies=[Depends(require_admin)])

MIN_PASSWORD = 8


def _page(request: Request, name: str, ctx: dict, status: int = 200):
    ctx = {"csrf_token": csrf.token_for(request), **ctx}
    return request.app.state.templates.TemplateResponse(
        request, name, ctx, status_code=status)


def _list_page(request: Request, user, values=None, error=None, status=200):
    return _page(request, "admin/users.html", {
        "title": "Users", "user": user, "min_password": MIN_PASSWORD, "people": users.all_users(request.app.state.db_path),
        "values": values or {"email": "", "display_name": "", "role": "editor"},
        "error": error}, status)


def _target(request: Request, user_id: int):
    target = users.get_user(request.app.state.db_path, user_id)
    if target is None:
        raise HTTPException(404)
    return target


@router.get("")
def user_list(request: Request, user=Depends(current_user)):
    return _list_page(request, user)


@router.post("/new", dependencies=[Depends(csrf.verify)])
def create(request: Request, user=Depends(current_user), email: str = Form(""),
           display_name: str = Form(""), role: str = Form("editor"),
           password: str = Form("")):
    values = {"email": email, "display_name": display_name, "role": role}
    error = None
    if "@" not in email or not display_name.strip():
        error = "An email and a display name are required."
    elif role == "admin":
        error = "There is exactly one Admin; use the handover to appoint another."
    elif role != "editor":
        error = "The role must be Editor."
    elif len(password) < MIN_PASSWORD:
        error = f"The password must be at least {MIN_PASSWORD} characters."
    if not error:
        try:
            users.create_user(request.app.state.db_path, email=email,
                              display_name=display_name.strip(), password=password,
                              role=role)
            return RedirectResponse("/admin/users", status_code=303)
        except sqlite3.IntegrityError:
            error = "That email already has an account."
    return _list_page(request, user, values, error, 400)


def _set_active(request: Request, user, user_id: int, active: bool):
    _target(request, user_id)
    if user_id == user["id"]:
        raise HTTPException(400, "You cannot deactivate yourself.")
    users.set_active_by_id(request.app.state.db_path, user_id, active)
    return RedirectResponse("/admin/users", status_code=303)


@router.post("/{user_id}/deactivate", dependencies=[Depends(csrf.verify)])
def deactivate(request: Request, user_id: int, user=Depends(current_user)):
    return _set_active(request, user, user_id, False)


@router.post("/{user_id}/reactivate", dependencies=[Depends(csrf.verify)])
def reactivate(request: Request, user_id: int, user=Depends(current_user)):
    return _set_active(request, user, user_id, True)


@router.get("/{user_id}/handover")
def handover_confirm(request: Request, user_id: int, user=Depends(current_user)):
    target = _target(request, user_id)
    return _page(request, "admin/handover.html",
                 {"title": "Hand over the Admin role", "user": user, "target": target})


@router.post("/{user_id}/handover", dependencies=[Depends(csrf.verify)])
def handover(request: Request, user_id: int, user=Depends(current_user),
             confirm: str = Form("")):
    _target(request, user_id)
    if confirm != "yes":
        raise HTTPException(400, "Confirm the handover first.")
    try:
        users.hand_over(request.app.state.db_path, user["id"], user_id)
    except users.HandoverRefused:
        raise HTTPException(400, "The Admin role can be handed only to another active Editor.")
    return RedirectResponse("/admin/dashboard", status_code=303)
