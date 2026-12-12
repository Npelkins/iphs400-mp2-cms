"""Admin console: list, create, edit, delete, preview, Publish and Unpublish
Posts and Pages. Both kinds follow the same rules, so one set of handlers is
registered once per section (`posts`, `pages`)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app import content, csrf, users
from app.markdown import render
from app.routes.auth import current_user, require_admin

router = APIRouter(prefix="/admin", dependencies=[Depends(current_user)])

SECTIONS = {"posts": "post", "pages": "page"}
LIST_URL = "/admin/posts"  # the one content list shows both kinds

_NOT_LIVE = ("{what}. The change is not live until you run `cms publish` and "
             "`cms deploy`.")


def _page(request: Request, name: str, ctx: dict, status: int = 200):
    ctx = {"csrf_token": csrf.token_for(request), **ctx}
    return request.app.state.templates.TemplateResponse(
        request, name, ctx, status_code=status)


def _validate(title: str, slug: str) -> tuple[str, str, str | None]:
    title = title.strip()
    slug = slug.strip() or content.slugify(title)
    if not title:
        return title, slug, "A title is required."
    if not content.SLUG_RE.match(slug):
        return title, slug, "The slug must be lowercase letters, digits and hyphens."
    return title, slug, None


def _int(text: str, default: int = 0) -> int | None:
    try:
        return int(text) if text.strip() else default
    except ValueError:
        return None


def _filter(value: str, allowed: tuple[str, ...]) -> str | None:
    if value and value not in allowed:
        raise HTTPException(400, f"Unknown filter value “{value}”.")
    return value or None


@router.get("/dashboard")
def dashboard(request: Request, user=Depends(current_user)):
    db = request.app.state.db_path
    return _page(request, "admin/dashboard.html", {
        "title": "Dashboard", "user": user, "counts": content.counts(db),
        "review": [(i, content.can_edit(user, i))
                   for i in content.list_items(db, status="draft")]})


@router.get("/posts")
@router.get("/pages")
def content_list(request: Request, user=Depends(current_user), kind: str = "",
                 status: str = "", author: str = ""):
    db = request.app.state.db_path
    kind = _filter(kind, tuple(SECTIONS.values()))
    status = _filter(status, ("draft", "published"))
    author_id = _int(author, default=None)
    if author.strip() and author_id is None:
        raise HTTPException(400, "Unknown author.")
    items = content.list_items(db, kind=kind, status=status, author_id=author_id)
    rows = [(i, content.can_edit(user, i), content.can_delete(user, i))
            for i in items]
    return _page(request, "admin/post_list.html", {
        "title": "Content", "rows": rows, "can_publish": content.can_publish(user),
        "authors": users.list_users(db),
        "selected": {"kind": kind or "", "status": status or "",
                     "author": str(author_id or "")},
        "flash": request.session.pop("flash", None)})


@router.post("/preview", dependencies=[Depends(csrf.verify)])
def preview(request: Request, body: str = Form("")):
    return _page(request, "admin/preview.html",
                 {"title": "Preview", "html": render(body), "body": body})


def _register(section: str, kind: str) -> None:
    base = f"/{section}"

    def load(request: Request, item_id: int):
        item = content.get_item(request.app.state.db_path, item_id)
        if item is None or item["kind"] != kind:
            raise HTTPException(404)
        return item

    def form_page(request, item, values, error=None, status=200):
        return _page(request, "admin/post_form.html", {
            "title": f"{'Edit' if item else 'New'} {kind}", "item": item,
            "kind": kind, "section": section,
            "needs_correction": bool(item and content.ever_published(item)), "values": values, "error": error,
            "all_pages": content.pages(request.app.state.db_path)}, status)

    def read_fields(request, title, slug, body, nav_order, is_home, related_page_id):
        """Validate the form; return (clean values for the store, display values, error)."""
        title, slug, error = _validate(title, slug)
        shown = {"title": title, "slug": slug, "body": body, "nav_order": nav_order,
                 "is_home": bool(is_home), "related_page_id": related_page_id}
        fields = {"title": title, "slug": slug, "body": body}
        if kind == "page":
            order = _int(nav_order)
            if order is None:
                error = error or "Nav order must be a whole number."
            fields.update(nav_order=order or 0, is_home=bool(is_home))
        else:
            related = _int(related_page_id, default=None)
            if related_page_id.strip() and (
                    related is None
                    or content.get_page(request.app.state.db_path, related) is None):
                error = error or "The Related page must be one of the Pages."
            fields.update(related_page_id=related)
        return fields, shown, error

    def save(request, fields, shown, item, apply):
        try:
            apply(request.app.state.db_path, **fields)
            return RedirectResponse(LIST_URL, status_code=303)
        except content.SlugTaken:
            error = f"The slug “{fields['slug']}” is already used by another item."
        except content.CorrectionRequired:
            error = ("This was Published before, so every save needs a Correction "
                     "note, even for a typo (“Typo fixed”).")
        except content.SlugLocked:
            error = "The slug is locked once an item has been Published."
        return form_page(request, item, shown, error, 400)

    @router.get(f"{base}/new")
    def new_form(request: Request):
        return form_page(request, None, {"title": "", "slug": "", "body": "",
                                         "nav_order": "0", "is_home": False,
                                         "related_page_id": ""})

    @router.post(f"{base}/new", dependencies=[Depends(csrf.verify)])
    def create(request: Request, user=Depends(current_user), title: str = Form(""),
               slug: str = Form(""), body: str = Form(""), nav_order: str = Form("0"),
               is_home: str = Form(""), related_page_id: str = Form("")):
        fields, shown, error = read_fields(request, title, slug, body, nav_order,
                                           is_home, related_page_id)
        if error:
            return form_page(request, None, shown, error, 400)
        return save(request, fields, shown, None,
                    lambda db, **f: content.create_item(db, kind=kind,
                                                        author_id=user["id"], **f))

    @router.get(base + "/{item_id}/edit")
    def edit_form(request: Request, item_id: int, user=Depends(current_user)):
        item = load(request, item_id)
        if not content.can_edit(user, item):
            raise HTTPException(403, "Only the Admin can edit anything ever Published.")
        return form_page(request, item, {**dict(item), "is_home": bool(item["is_home"]),
                                         "related_page_id": item["related_page_id"] or ""})

    @router.post(base + "/{item_id}/edit", dependencies=[Depends(csrf.verify)])
    def edit(request: Request, item_id: int, title: str = Form(""), slug: str = Form(""),
             body: str = Form(""), nav_order: str = Form("0"), is_home: str = Form(""),
             related_page_id: str = Form(""), correction: str = Form(""),
             user=Depends(current_user)):
        item = load(request, item_id)
        if not content.can_edit(user, item):
            raise HTTPException(403, "Only the Admin can edit anything ever Published.")
        fields, shown, error = read_fields(request, title, slug, body, nav_order,
                                           is_home, related_page_id)
        shown["correction"] = correction
        if error:
            return form_page(request, item, shown, error, 400)
        return save(request, fields, shown, item,
                    lambda db, **f: content.update_item(db, item_id,
                                                        correction=correction, **f))

    @router.post(base + "/{item_id}/delete", dependencies=[Depends(csrf.verify)])
    def delete(request: Request, item_id: int, user=Depends(current_user)):
        item = load(request, item_id)
        if content.ever_published(item):
            raise HTTPException(
                403, "Anything that was ever Published can be Unpublished but not deleted.")
        if not content.can_delete(user, item):
            raise HTTPException(403, "You cannot delete this item.")
        naming = content.posts_naming(request.app.state.db_path, item_id)
        if naming:
            raise HTTPException(
                403, f"{naming} {'Post names' if naming == 1 else 'Posts name'} this "
                     "Page as its Related page; change those Posts first.")
        content.delete_item(request.app.state.db_path, item_id)
        return RedirectResponse(LIST_URL, status_code=303)

    def transition(request: Request, item_id: int, action, what: str):
        load(request, item_id)
        try:
            action(request.app.state.db_path, item_id)
        except content.InvalidTransition:
            raise HTTPException(400, "That item is not in a state that allows this.")
        request.session["flash"] = _NOT_LIVE.format(what=what)
        return RedirectResponse(LIST_URL, status_code=303)

    admin_only = [Depends(csrf.verify), Depends(require_admin)]

    @router.post(base + "/{item_id}/publish", dependencies=admin_only)
    def publish(request: Request, item_id: int):
        return transition(request, item_id, content.publish, "Published")

    @router.post(base + "/{item_id}/unpublish", dependencies=admin_only)
    def unpublish(request: Request, item_id: int):
        return transition(request, item_id, content.unpublish, "Unpublished")


for _section, _kind in SECTIONS.items():
    _register(_section, _kind)
