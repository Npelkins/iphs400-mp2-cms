"""The FastAPI application.

T00 (already done): the admin console answers at /admin and the public site
answers at /. That is the whole skeleton — it exists so you can prove the stack
runs before you build anything on it.

Add your routes in their own modules (app/routes/posts.py and so on) and include
them here. Keep this file small.
"""
from __future__ import annotations

import warnings
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app import csrf, links, publish, settings, users
from app.db import connect
from app.routes import auth, content as content_routes, users as user_routes

templates = Jinja2Templates(directory=str(settings.TEMPLATES),
                            context_processors=[links.context])


def create_app(database_path: Path | None = None) -> FastAPI:
    app = FastAPI(title="IPHS 400 MP2 CMS")
    app.state.db_path = Path(database_path or settings.DATABASE_PATH)
    app.state.templates = templates
    if settings.SECRET_KEY == settings.DEV_SECRET_KEY:
        warnings.warn("CMS_SECRET_KEY is not set; session cookies are forgeable.")
    with connect(app.state.db_path):
        pass  # creates the schema on a fresh database
    # https_only is off: the console runs locally over http (ADR-001).
    app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY,
                       same_site="lax", https_only=False, max_age=60 * 60 * 12)

    @app.exception_handler(auth.NotSignedIn)
    def not_signed_in(request: Request, exc: auth.NotSignedIn):
        return RedirectResponse("/login", status_code=303)

    @app.exception_handler(auth.NotAllowed)
    def not_allowed(request: Request, exc: auth.NotAllowed):
        user_id = request.session.get("user_id")
        return templates.TemplateResponse(
            request, "admin/denied.html",
            {"title": "Not allowed", "csrf_token": csrf.token_for(request),
             "user": users.get_user(request.app.state.db_path, user_id)},
            status_code=403)

    app.include_router(auth.router)
    app.include_router(content_routes.router)  # before the /admin catch-all
    app.include_router(user_routes.router)

    # Catch-all for unknown /admin/... URLs: anonymous visitors are sent to sign
    # in, signed-in users get a 404. /admin itself (the public landing, T00) is
    # registered below on the app.
    admin = APIRouter(prefix="/admin", dependencies=[Depends(auth.current_user)])

    @admin.get("/{rest:path}")
    def admin_unknown(rest: str):
        raise HTTPException(status_code=404)

    app.include_router(admin)

    @app.get("/admin")
    def admin_home(request: Request):
        return templates.TemplateResponse(
            request, "admin/hello.html", {"title": "Admin"}
        )

    @app.get("/static/style.css")
    def stylesheet():
        return Response(publish.CSS, media_type="text/css")

    @app.get("/")
    def public_home(request: Request):
        return templates.TemplateResponse(
            request, "public/home.html",
            {"title": settings.SITE_TITLE, "items": []},
        )

    # Your ticket work plugs in here, e.g.
    #   from app.routes import posts
    #   app.include_router(posts.router)
    return app


app = create_app()
