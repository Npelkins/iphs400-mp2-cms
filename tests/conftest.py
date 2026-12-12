"""Shared test fixtures.

`client` gives you the app. `client_as(role)` gives you a client that is logged
in as a seeded user of that role — it works as soon as your login route exists,
so access-control tests stay one line:

    def test_editor_cannot_manage_users(client_as):
        assert client_as("editor").get("/admin/users").status_code in (302, 403)
"""
from __future__ import annotations

import os
import re
import tempfile
from urllib.parse import urljoin

import pytest
from fastapi.testclient import TestClient

os.environ["CMS_DATABASE"] = os.path.join(tempfile.mkdtemp(), "import-time.db")  # never touch the repo cms.db
os.environ.setdefault("CMS_SITE_TITLE", "What AI Makes of Sancho Panza")
os.environ.setdefault("CMS_SECRET_KEY", "test-secret-not-for-production")

from app.main import create_app  # noqa: E402
from app.users import create_user  # noqa: E402

# Matches scripts/seed_demo.py. Passwords come from the environment there; in
# tests they are fixed and meaningless.
DEMO_USERS = {
    "admin": {"email": "admin@example.test", "password": "test-admin-pw"},
    "editor": {"email": "editor@example.test", "password": "test-editor-pw"},
}


LINK_ATTR = re.compile(r'\b(href|action|formaction)="([^"#]*)"')


class ResolvingClient(TestClient):
    """A TestClient whose HTML responses have relative links resolved to absolute
    app paths, so tests assert where a link points, not how it is spelled. The
    untouched page is kept as `response.raw_html`."""

    def request(self, method, url, **kwargs):
        response = super().request(method, url, **kwargs)
        if "text/html" in response.headers.get("content-type", ""):
            here = response.url.path
            raw = response.text
            response.raw_html = raw

            def resolve(match):
                attr, target = match.groups()
                if target.startswith(("/", "http", "mailto:")) or not target:
                    return match.group(0)
                return f'{attr}="{urljoin(here, target)}"'

            response._content = LINK_ATTR.sub(resolve, raw).encode("utf-8")
            response.__dict__.pop("_text", None)
        return response


def csrf_from(html: str) -> str:
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert match, "no csrf_token field in the form"
    return match.group(1)


@pytest.fixture
def make_app(tmp_path):
    """Build apps on one fresh temporary SQLite database, with DEMO_USERS in it."""
    db_path = tmp_path / "test.db"
    create_app(database_path=db_path)  # creates the schema
    for role, user in DEMO_USERS.items():
        create_user(db_path, email=user["email"], display_name=role.title(),
                    password=user["password"], role=role)

    def _make() -> TestClient:
        return ResolvingClient(create_app(database_path=db_path))

    _make.db_path = db_path
    return _make


@pytest.fixture
def client(make_app) -> TestClient:
    return make_app()


@pytest.fixture
def client_as(make_app):
    """Return a factory: client_as("editor") -> a logged-in TestClient."""

    def _login(role: str) -> TestClient:
        user = DEMO_USERS[role]
        c = make_app()
        page = c.get("/login")
        if page.status_code == 404:
            pytest.skip("No /login route yet — build the login ticket first.")
        response = c.post("/login", data={"email": user["email"],
                                          "password": user["password"],
                                          "csrf_token": csrf_from(page.text)},
                          follow_redirects=False)
        assert response.status_code in (200, 302, 303), (
            f"Login as {role} failed with {response.status_code}")
        return c

    return _login
