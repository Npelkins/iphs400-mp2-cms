"""T01: sign in and out, roles, CSRF, deactivation."""
import sqlite3

import pytest

from app.users import set_active
from conftest import DEMO_USERS, csrf_from


def login(c, email, password, token=None):
    if token is None:
        token = csrf_from(c.get("/login").text)
    return c.post("/login", data={"email": email, "password": password,
                                  "csrf_token": token}, follow_redirects=False)


def test_users_table_stores_argon2_hash_not_plain_password(make_app):
    make_app()
    row = sqlite3.connect(make_app.db_path).execute(
        "select password_hash, role, active, created_at from users "
        "where email = ?", (DEMO_USERS["admin"]["email"],)).fetchone()
    assert row[0].startswith("$argon2")
    assert "test-admin-pw" not in row[0]
    assert row[1] == "admin" and row[2] == 1 and row[3]


def test_email_is_unique(make_app):
    from app.users import create_user
    with pytest.raises(sqlite3.IntegrityError):
        create_user(make_app.db_path, email=DEMO_USERS["admin"]["email"],
                    display_name="Dup", password="x", role="editor")


def test_each_test_gets_its_own_database(make_app, tmp_path):
    assert make_app.db_path.parent == tmp_path


@pytest.mark.parametrize("role", ["admin", "editor"])
def test_user_signs_in_and_reaches_dashboard(client_as, role):
    c = client_as(role)
    assert c.get("/admin/dashboard").status_code == 200


def test_anonymous_is_sent_to_sign_in(client):
    r = client.get("/admin/dashboard", follow_redirects=False)
    assert r.status_code in (302, 303) and r.headers["location"] == "/login"


def test_admin_landing_stays_public(client):
    assert client.get("/admin").status_code == 200


def test_unknown_admin_page_is_protected(client):
    r = client.get("/admin/users", follow_redirects=False)
    assert r.status_code in (302, 303)


def test_wrong_password_and_unknown_email_share_one_message(client):
    a = login(client, DEMO_USERS["admin"]["email"], "nope")
    b = login(client, "nobody@example.test", "nope")
    assert a.status_code == b.status_code == 400
    assert "Email or password is wrong" in a.text
    assert "Email or password is wrong" in b.text
    assert client.get("/admin/dashboard", follow_redirects=False).status_code == 303


def test_login_without_csrf_token_is_refused(client):
    r = client.post("/login", data={"email": DEMO_USERS["admin"]["email"],
                                    "password": DEMO_USERS["admin"]["password"]},
                    follow_redirects=False)
    assert r.status_code == 403


def test_login_with_bad_csrf_token_is_refused(client):
    r = login(client, DEMO_USERS["admin"]["email"],
              DEMO_USERS["admin"]["password"], token="forged")
    assert r.status_code == 403


def test_sign_out_ends_session(client_as):
    c = client_as("admin")
    token = csrf_from(c.get("/admin/dashboard").text)
    assert c.post("/logout", data={"csrf_token": token},
                  follow_redirects=False).status_code == 303
    assert c.get("/admin/dashboard", follow_redirects=False).status_code == 303


def test_sign_out_without_csrf_token_is_refused(client_as):
    c = client_as("admin")
    assert c.post("/logout", follow_redirects=False).status_code == 403
    assert c.get("/admin/dashboard").status_code == 200


def test_deactivated_user_cannot_sign_in(make_app, client):
    set_active(make_app.db_path, DEMO_USERS["editor"]["email"], False)
    r = login(client, DEMO_USERS["editor"]["email"],
              DEMO_USERS["editor"]["password"])
    assert r.status_code == 400 and "Email or password is wrong" in r.text


def test_deactivation_ends_existing_session(make_app, client_as):
    c = client_as("editor")
    assert c.get("/admin/dashboard").status_code == 200
    set_active(make_app.db_path, DEMO_USERS["editor"]["email"], False)
    assert c.get("/admin/dashboard", follow_redirects=False).status_code == 303


def test_tampered_session_cookie_is_rejected(client_as):
    c = client_as("admin")
    c.cookies.set("session", "forged.value.here")
    assert c.get("/admin/dashboard", follow_redirects=False).status_code == 303


def test_passwords_never_appear_in_responses(client):
    r = login(client, DEMO_USERS["admin"]["email"], "secret-wrong-pw")
    assert "secret-wrong-pw" not in r.text
