"""T02: drafting Posts, slugs, permissions, and the shared Markdown renderer."""
import pytest

from app.content import slugify
from app.markdown import render
from conftest import csrf_from

QUOTE = "«Yo fingí aquello, por escaparme de las riñas de mi señor don Quijote.»"


def create(c, title="Hello", body="text", slug="", path="/admin/posts/new"):
    token = csrf_from(c.get(path).text)
    return c.post(path, data={"title": title, "body": body, "slug": slug,
                              "csrf_token": token}, follow_redirects=False)


def token(c):
    return csrf_from(c.get("/admin/posts/new").text)


def only_id(c):
    import re
    return int(re.findall(r"/admin/posts/(\d+)/edit", c.get("/admin/posts").text)[0])


# --- renderer ---------------------------------------------------------------

def test_quotation_survives_byte_for_byte():
    assert QUOTE in render(QUOTE)


def test_table_renders():
    assert "<table>" in render("| a | b |\n|---|---|\n| 1 | 2 |\n")


def test_script_and_onerror_stripped():
    out = render('<script>alert(1)</script>\n\n<img src=x onerror="alert(1)">')
    assert "<script" not in out and "onerror" not in out and "alert(1)" not in out


def test_javascript_links_stripped():
    out = render("[x](javascript:alert(1))\n\n<a href=\"javascript:alert(2)\">y</a>")
    assert "href=\"javascript" not in out


def test_typographer_off():
    assert "..." in render('"quoted" ... text') and "&hellip;" not in render("...")


def test_preview_route_uses_renderer(client_as):
    c = client_as("editor")
    r = c.post("/admin/preview", data={"body": QUOTE + "\n\n<script>x</script>",
                                       "csrf_token": token(c)})
    assert QUOTE in r.text and "<script>x" not in r.text


def test_preview_requires_csrf(client_as):
    assert client_as("editor").post("/admin/preview", data={"body": "x"}).status_code == 403


# --- slugs ------------------------------------------------------------------

def test_slugify():
    assert slugify("Ginés") == "gines"
    assert slugify("  ¿Qué dijo Sancho?  ") == "que-dijo-sancho"


# --- create / list ----------------------------------------------------------

def test_create_post_starts_as_draft_with_author(client_as):
    c = client_as("editor")
    assert create(c, "Ginés").status_code == 303
    page = c.get("/admin/posts").text
    assert "Ginés" in page and "Post" in page and "Draft" in page and "Editor" in page


def test_blank_slug_is_suggested_from_title(client_as):
    c = client_as("admin")
    create(c, "Ginés")
    assert 'value="gines"' in c.get(f"/admin/posts/{only_id(c)}/edit").text


def test_duplicate_slug_refused(client_as):
    c = client_as("admin")
    create(c, "One", slug="same")
    r = create(c, "Two", slug="same")
    assert r.status_code == 400 and "already used" in r.text


def test_invalid_slug_refused(client_as):
    assert create(client_as("admin"), "x", slug="Bad Slug!").status_code == 400


def test_title_required(client_as):
    assert create(client_as("admin"), "  ").status_code == 400


def test_forms_carry_csrf(client_as):
    c = client_as("admin")
    create(c, "A")
    for path in ("/admin/posts/new", f"/admin/posts/{only_id(c)}/edit", "/admin/posts"):
        assert 'name="csrf_token"' in c.get(path).text


def test_create_without_csrf_refused(client_as):
    r = client_as("admin").post("/admin/posts/new", data={"title": "x", "body": ""})
    assert r.status_code == 403


# --- edit -------------------------------------------------------------------

def test_editor_can_edit_admins_draft(make_app, client_as):
    a = client_as("admin"); create(a, "Mine", slug="mine")
    e = client_as("editor"); pid = only_id(e)
    r = e.post(f"/admin/posts/{pid}/edit", data={"title": "Changed", "body": "b",
               "slug": "mine", "csrf_token": csrf_from(e.get(f"/admin/posts/{pid}/edit").text)},
               follow_redirects=False)
    assert r.status_code == 303 and "Changed" in e.get("/admin/posts").text


def test_edit_keeps_own_slug_without_conflict(client_as):
    c = client_as("admin"); create(c, "A", slug="a"); pid = only_id(c)
    r = c.post(f"/admin/posts/{pid}/edit", data={"title": "A2", "body": "", "slug": "a",
               "csrf_token": csrf_from(c.get(f"/admin/posts/{pid}/edit").text)},
               follow_redirects=False)
    assert r.status_code == 303


def test_ever_published_cannot_be_edited(make_app, client_as):
    create(client_as("admin"), "A", slug="a")
    e = client_as("editor"); pid = only_id(e)
    mark_published(make_app.db_path, pid)
    assert e.get(f"/admin/posts/{pid}/edit").status_code == 403


# --- delete -----------------------------------------------------------------

def mark_published(db_path, pid):
    import sqlite3
    with sqlite3.connect(db_path) as db:
        db.execute("update content set status='published', first_published_at='2026-01-01T00:00:00+00:00' where id=?", (pid,))


def delete(c, pid):
    return c.post(f"/admin/posts/{pid}/delete", data={"csrf_token": token(c)},
                  follow_redirects=False)


def test_editor_deletes_own_draft(client_as):
    c = client_as("editor"); create(c, "Mine"); pid = only_id(c)
    assert delete(c, pid).status_code == 303
    assert "Mine" not in c.get("/admin/posts").text


def test_editor_cannot_delete_others_draft(make_app, client_as):
    a = client_as("admin"); create(a, "Theirs")
    e = client_as("editor")
    assert delete(e, only_id(e)).status_code == 403
    assert "Theirs" in e.get("/admin/posts").text


def test_admin_deletes_any_draft(make_app, client_as):
    e = client_as("editor"); create(e, "E's")
    a = client_as("admin")
    assert delete(a, only_id(a)).status_code == 303


def test_ever_published_cannot_be_deleted(make_app, client_as):
    a = client_as("admin"); create(a, "P"); pid = only_id(a)
    mark_published(make_app.db_path, pid)
    assert delete(a, pid).status_code == 403


def test_delete_requires_csrf(client_as):
    c = client_as("admin"); create(c, "A")
    assert c.post(f"/admin/posts/{only_id(c)}/delete").status_code == 403


def test_anonymous_redirected(client):
    assert client.get("/admin/posts", follow_redirects=False).status_code == 303
