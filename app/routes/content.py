"""Admin console: list, create, edit, delete and preview Posts."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app import content, csrf
from app.markdown import render
from app.routes.auth import current_user, require_admin

router = APIRouter(prefix="/admin", dependencies=[Depends(current_user)])


def _page(request: Request, name: str, ctx: dict, status: int = 200):
    ctx = {"csrf_token": csrf.token_for(request), **ctx}
    return request.app.state.templates.TemplateResponse(
        request, name, ctx, status_code=status)


def _load(request: Request, item_id: int):
    item = content.get_item(request.app.state.db_path, item_id)
    if item is None or item["kind"] != "post":
        raise HTTPException(404)
    return item


def _form_page(request, item, values, error=None, status=200):
    return _page(request, "admin/post_form.html", {
        "title": "Edit post" if item else "New post", "item": item,
        "values": values, "error": error}, status)


def _validate(title: str, slug: str) -> tuple[str, str, str | None]:
    title = title.strip()
    slug = slug.strip() or content.slugify(title)
    if not title:
        return title, slug, "A title is required."
    if not content.SLUG_RE.match(slug):
        return title, slug, "The slug must be lowercase letters, digits and hyphens."
    return title, slug, None


@router.get("/posts")
def post_list(request: Request, user=Depends(current_user)):
    items = content.list_items(request.app.state.db_path)
    rows = [(i, content.can_edit(i), content.can_delete(user, i)) for i in items]
    return _page(request, "admin/post_list.html", {
        "title": "Content", "rows": rows, "can_publish": content.can_publish(user),
        "flash": request.session.pop("flash", None)})


@router.get("/posts/new")
def new_form(request: Request):
    return _form_page(request, None, {"title": "", "slug": "", "body": ""})


@router.post("/posts/new", dependencies=[Depends(csrf.verify)])
def create(request: Request, user=Depends(current_user), title: str = Form(""),
           slug: str = Form(""), body: str = Form("")):
    title, slug, error = _validate(title, slug)
    values = {"title": title, "slug": slug, "body": body}
    if not error:
        try:
            content.create_item(request.app.state.db_path, kind="post", title=title,
                                slug=slug, body=body, author_id=user["id"])
            return RedirectResponse("/admin/posts", status_code=303)
        except content.SlugTaken:
            error = f"The slug “{slug}” is already used by another item."
    return _form_page(request, None, values, error, 400)


@router.get("/posts/{item_id}/edit")
def edit_form(request: Request, item_id: int):
    item = _load(request, item_id)
    if not content.can_edit(item):
        raise HTTPException(403, "Published content cannot be edited here.")
    return _form_page(request, item, item)


@router.post("/posts/{item_id}/edit", dependencies=[Depends(csrf.verify)])
def edit(request: Request, item_id: int, title: str = Form(""),
         slug: str = Form(""), body: str = Form("")):
    item = _load(request, item_id)
    if not content.can_edit(item):
        raise HTTPException(403, "Published content cannot be edited here.")
    title, slug, error = _validate(title, slug)
    if not error:
        try:
            content.update_item(request.app.state.db_path, item_id, title=title,
                                slug=slug, body=body)
            return RedirectResponse("/admin/posts", status_code=303)
        except content.SlugTaken:
            error = f"The slug “{slug}” is already used by another item."
        except content.SlugLocked:
            error = "The slug is locked once an item has been Published."
    return _form_page(request, item, {"title": title, "slug": slug, "body": body},
                      error, 400)


@router.post("/posts/{item_id}/delete", dependencies=[Depends(csrf.verify)])
def delete(request: Request, item_id: int, user=Depends(current_user)):
    item = _load(request, item_id)
    if content.ever_published(item):
        raise HTTPException(
            403, "Anything that was ever Published can be Unpublished but not deleted.")
    if not content.can_delete(user, item):
        raise HTTPException(403, "You cannot delete this item.")
    content.delete_item(request.app.state.db_path, item_id)
    return RedirectResponse("/admin/posts", status_code=303)


@router.post("/preview", dependencies=[Depends(csrf.verify)])
def preview(request: Request, body: str = Form("")):
    return _page(request, "admin/preview.html",
                 {"title": "Preview", "html": render(body), "body": body})


_NOT_LIVE = ("{what}. The change is not live until you run `cms publish` and "
             "`cms deploy`.")


def _transition(request: Request, item_id: int, action, what: str):
    _load(request, item_id)
    try:
        action(request.app.state.db_path, item_id)
    except content.InvalidTransition:
        raise HTTPException(400, "That item is not in a state that allows this.")
    request.session["flash"] = _NOT_LIVE.format(what=what)
    return RedirectResponse("/admin/posts", status_code=303)


@router.post("/posts/{item_id}/publish", dependencies=[Depends(csrf.verify), Depends(require_admin)])
def publish(request: Request, item_id: int):
    return _transition(request, item_id, content.publish, "Published")


@router.post("/posts/{item_id}/unpublish", dependencies=[Depends(csrf.verify), Depends(require_admin)])
def unpublish(request: Request, item_id: int):
    return _transition(request, item_id, content.unpublish, "Unpublished")
