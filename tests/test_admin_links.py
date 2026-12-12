"""Admin console links are relative (no root-absolute href/src/action) and all resolve."""
import re
from urllib.parse import urljoin

import pytest

from conftest import csrf_from
from test_t04_pages import make

ATTR = re.compile(r'\b(href|action|formaction|src)="([^"]*)"')


def screens(admin, editor):
    draft = make(admin, "post", "A draft", "a-draft")
    return {
        "/login": admin.__class__(admin.app).get("/login"),
        "/admin/dashboard": admin.get("/admin/dashboard"),
        "/admin/posts": admin.get("/admin/posts"),
        "/admin/pages/new": admin.get("/admin/pages/new"),
        f"/admin/posts/{draft}/edit": admin.get(f"/admin/posts/{draft}/edit"),
        "/admin/users": admin.get("/admin/users"),
        "/admin/users/2/handover": admin.get("/admin/users/2/handover"),
        "/admin/denied": editor.get("/admin/users"),
    }


def test_no_root_absolute_links_in_any_admin_page(client_as):
    admin, editor = client_as("admin"), client_as("editor")
    for path, response in screens(admin, editor).items():
        assert response.status_code in (200, 403), path
        for attr, target in ATTR.findall(response.raw_html):
            assert not target.startswith("/"), (path, attr, target)


def test_every_get_link_resolves_to_a_real_page(client_as):
    admin, editor = client_as("admin"), client_as("editor")
    for path, response in screens(admin, editor).items():
        here = response.url.path
        client = editor if path == "/admin/denied" else admin
        for attr, target in ATTR.findall(response.raw_html):
            if attr != "href" or target.startswith(("http", "mailto:")) or not target:
                continue
            assert client.get(urljoin(here, target)).status_code == 200, (path, target)


def test_forms_post_to_the_right_place_from_a_nested_page(client_as):
    admin = client_as("admin")
    pid = make(admin, "post", "Nested", "nested")
    page = admin.get(f"/admin/posts/{pid}/edit")
    action = re.search(r'<form method="post" action="([^"]+)"', page.raw_html).group(1)
    assert action == "edit"                      # relative to /admin/posts/<id>/edit
    assert page.url.path.rsplit("/", 1)[0] + "/" + action == f"/admin/posts/{pid}/edit"
    r = admin.post(urljoin(page.url.path, action),
                   data={"title": "Nested v2", "slug": "nested", "body": "",
                         "csrf_token": csrf_from(page.text)}, follow_redirects=False)
    assert r.status_code == 303 and "Nested v2" in admin.get("/admin/posts").text
