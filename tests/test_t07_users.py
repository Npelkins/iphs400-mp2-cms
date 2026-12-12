"""T07: the Admin manages users; the Editor is refused with a proper page."""
import re
import sqlite3

from app.users import authenticate
from conftest import DEMO_USERS, csrf_from
from test_t04_pages import make


def uid(make_app, email):
    with sqlite3.connect(make_app.db_path) as db:
        return db.execute("select id from users where email=?", (email,)).fetchone()[0]


def user_row(make_app, email):
    with sqlite3.connect(make_app.db_path) as db:
        db.row_factory = sqlite3.Row
        return db.execute("select * from users where email=?", (email,)).fetchone()


def post(c, path, **data):
    token = csrf_from(c.get("/admin/dashboard").text)
    return c.post(path, data={"csrf_token": token, **data}, follow_redirects=False)


def new_user(c, **kw):
    data = {"email": "new@example.test", "display_name": "New Person",
            "role": "editor", "password": "long-enough-pw", **kw}
    return post(c, "/admin/users/new", **data)


ADMIN, EDITOR = DEMO_USERS["admin"]["email"], DEMO_USERS["editor"]["email"]


# --- create -----------------------------------------------------------------

def test_admin_creates_an_editor_who_can_sign_in(make_app, client_as):
    a = client_as("admin")
    assert new_user(a).status_code == 303
    row = user_row(make_app, "new@example.test")
    assert row["role"] == "editor" and row["active"] == 1 and row["display_name"] == "New Person"
    assert row["password_hash"].startswith("$argon2") and "long-enough-pw" not in row["password_hash"]
    assert authenticate(make_app.db_path, "new@example.test", "long-enough-pw")


def test_create_refuses_duplicate_email_short_password_and_second_admin(make_app, client_as):
    a = client_as("admin")
    assert new_user(a, email=EDITOR).status_code == 400
    assert new_user(a, password="short").status_code == 400
    r = new_user(a, role="admin")
    assert r.status_code == 400 and "handover" in r.text.lower()
    assert new_user(a, display_name="  ").status_code == 400
    assert new_user(a, role="owner").status_code == 400
    assert user_row(make_app, "new@example.test") is None


def test_user_list_shows_users_and_forms_carry_csrf(client_as):
    a = client_as("admin")
    html = a.get("/admin/users").text
    assert EDITOR in html and ADMIN in html
    assert html.count('name="csrf_token"') >= 2


def test_create_requires_csrf(client_as):
    a = client_as("admin")
    r = a.post("/admin/users/new", data={"email": "x@example.test", "display_name": "X",
                                         "role": "editor", "password": "long-enough-pw"})
    assert r.status_code == 403


# --- deactivate / reactivate -------------------------------------------------

def test_deactivate_blocks_sign_in_and_existing_session_and_keeps_authorship(make_app, client_as):
    e = client_as("editor"); make(e, "post", "Editor draft", "editor-draft")
    a = client_as("admin")
    assert post(a, f"/admin/users/{uid(make_app, EDITOR)}/deactivate").status_code == 303
    assert e.get("/admin/dashboard", follow_redirects=False).status_code == 303
    fresh = make_app()
    page = fresh.get("/login")
    r = fresh.post("/login", data={"email": EDITOR, "password": DEMO_USERS["editor"]["password"],
                                   "csrf_token": csrf_from(page.text)})
    assert r.status_code == 400
    listing = a.get("/admin/posts").text
    assert "Editor draft" in listing and "<td>Editor</td>" in listing


def test_reactivate_restores_access(make_app, client_as):
    a = client_as("admin"); eid = uid(make_app, EDITOR)
    post(a, f"/admin/users/{eid}/deactivate")
    assert post(a, f"/admin/users/{eid}/reactivate").status_code == 303
    assert user_row(make_app, EDITOR)["active"] == 1
    assert client_as("editor").get("/admin/dashboard").status_code == 200


def test_admin_cannot_deactivate_self(make_app, client_as):
    a = client_as("admin")
    r = post(a, f"/admin/users/{uid(make_app, ADMIN)}/deactivate")
    assert r.status_code == 400
    assert user_row(make_app, ADMIN)["active"] == 1
    assert a.get("/admin/dashboard").status_code == 200


def test_unknown_user_is_404(client_as):
    assert post(client_as("admin"), "/admin/users/999/deactivate").status_code == 404


# --- handover -----------------------------------------------------------------

def test_handover_needs_confirmation_step(make_app, client_as):
    a = client_as("admin"); eid = uid(make_app, EDITOR)
    page = a.get(f"/admin/users/{eid}/handover")
    assert page.status_code == 200 and "demote" in page.text.lower() and 'name="csrf_token"' in page.text
    assert post(a, f"/admin/users/{eid}/handover").status_code == 400      # not confirmed
    assert user_row(make_app, ADMIN)["role"] == "admin"


def test_handover_swaps_roles_leaving_exactly_one_admin(make_app, client_as):
    a = client_as("admin"); eid = uid(make_app, EDITOR)
    assert post(a, f"/admin/users/{eid}/handover", confirm="yes").status_code == 303
    assert user_row(make_app, EDITOR)["role"] == "admin"
    assert user_row(make_app, ADMIN)["role"] == "editor"
    with sqlite3.connect(make_app.db_path) as db:
        assert db.execute("select count(*) from users where role='admin' and active=1").fetchone()[0] == 1
    # the former Admin is now an Editor: denied, and the new Admin has the controls
    assert a.get("/admin/users").status_code == 403
    new_admin = client_as("editor")
    assert new_admin.get("/admin/users").status_code == 200


def test_handover_to_inactive_user_or_self_or_non_editor_is_refused(make_app, client_as):
    a = client_as("admin"); eid = uid(make_app, EDITOR)
    assert post(a, f"/admin/users/{uid(make_app, ADMIN)}/handover", confirm="yes").status_code == 400
    post(a, f"/admin/users/{eid}/deactivate")
    assert post(a, f"/admin/users/{eid}/handover", confirm="yes").status_code == 400
    assert user_row(make_app, ADMIN)["role"] == "admin"


def test_handover_requires_csrf(make_app, client_as):
    a = client_as("admin")
    r = a.post(f"/admin/users/{uid(make_app, EDITOR)}/handover", data={"confirm": "yes"})
    assert r.status_code == 403 and user_row(make_app, ADMIN)["role"] == "admin"


# --- Editor refused ------------------------------------------------------------

def test_editor_sees_no_user_management(client_as):
    e = client_as("editor")
    assert "/admin/users" not in e.get("/admin/dashboard").text
    assert "/admin/users" not in e.get("/admin/posts").text


def test_every_editor_user_request_is_refused(make_app, client_as):
    e = client_as("editor"); eid = uid(make_app, EDITOR); aid = uid(make_app, ADMIN)
    assert e.get("/admin/users").status_code == 403
    assert e.get(f"/admin/users/{eid}/handover").status_code == 403
    for path, data in (("/admin/users/new", {"email": "x@example.test", "display_name": "X",
                                             "role": "editor", "password": "long-enough-pw"}),
                       (f"/admin/users/{aid}/deactivate", {}),
                       (f"/admin/users/{eid}/handover", {"confirm": "yes"})):
        assert post(e, path, **data).status_code == 403, path
    assert user_row(make_app, ADMIN)["active"] == 1 and user_row(make_app, ADMIN)["role"] == "admin"
    assert user_row(make_app, "x@example.test") is None


def test_denied_page_is_a_full_console_page(client_as):
    e = client_as("editor")
    r = e.get("/admin/users")
    assert r.status_code == 403
    assert "only" in r.text.lower() and "Admin" in r.text
    assert 'href="/admin/dashboard"' in r.text            # links back to the dashboard
    assert 'action="/logout"' in r.text and 'name="csrf_token"' in r.text   # sign-out
    assert "<header>" in r.text and "<main>" in r.text    # inside the normal layout


def test_publish_url_gives_editor_the_same_denied_page(make_app, client_as):
    a = client_as("admin"); pid = make(a, "post", "P", "p")
    e = client_as("editor")
    r = post(e, f"/admin/posts/{pid}/publish")
    assert r.status_code == 403 and 'href="/admin/dashboard"' in r.text
    r = post(e, f"/admin/posts/{pid}/unpublish")
    assert r.status_code == 403 and 'href="/admin/dashboard"' in r.text


def test_anonymous_redirected(client):
    assert client.get("/admin/users", follow_redirects=False).status_code == 303


def test_database_refuses_a_second_admin(make_app):
    import pytest
    from app.users import create_user
    with pytest.raises(sqlite3.IntegrityError):
        create_user(make_app.db_path, email="second@example.test", display_name="Two",
                    password="long-enough-pw", role="admin")


def test_reactivate_is_refused_for_editor(make_app, client_as):
    e = client_as("editor")
    assert post(e, f"/admin/users/{uid(make_app, EDITOR)}/reactivate").status_code == 403
