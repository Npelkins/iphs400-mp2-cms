"""T06: dashboard counts, Drafts awaiting review, and the filterable content list."""
import re
import sqlite3

import pytest

from conftest import csrf_from
from test_t04_pages import act, make, publish


@pytest.fixture
def seeded(make_app, client_as):
    """Admin: page 'Pub Page' (published), draft page 'Admin Draft Page', post 'Pub Post'
    (published). Editor: draft post 'Editor Draft Post', draft page 'Editor Draft Page'."""
    a = client_as("admin"); e = client_as("editor")
    publish(a, "page", make(a, "page", "Pub Page", "pub-page"))
    make(a, "page", "Admin Draft Page", "admin-draft-page")
    publish(a, "post", make(a, "post", "Pub Post", "pub-post"))
    make(e, "post", "Editor Draft Post", "editor-draft-post")
    make(e, "page", "Editor Draft Page", "editor-draft-page")
    with sqlite3.connect(make_app.db_path) as db:
        for i, slug in enumerate(["pub-page", "admin-draft-page", "pub-post",
                                  "editor-draft-post", "editor-draft-page"]):
            db.execute("update content set updated_at=? where slug=?",
                       (f"2026-03-0{i + 1}T00:00:00+00:00", slug))
        ids = {r[0]: r[1] for r in db.execute("select email, id from users")}
    return a, e, ids


def titles(html):
    return re.findall(r"<td>(?:<a[^>]*>)?([^<]+)(?:</a>)?</td>\s*<td>(?:Post|Page)</td>", html)


def counts(html):
    return {k: int(v) for k, v in re.findall(r'data-count="([a-z-]+)">(\d+)<', html)}


def test_dashboard_counts(seeded):
    a, _, _ = seeded
    assert counts(a.get("/admin/dashboard").text) == {
        "post-draft": 1, "post-published": 1, "page-draft": 2, "page-published": 1}


def test_unpublished_item_counts_as_draft(seeded):
    a, _, _ = seeded
    pid = int(re.search(r"/admin/posts/(\d+)/unpublish", a.get("/admin/posts?kind=post&status=published").text).group(1))
    act(a, "post", pid, "unpublish")
    assert counts(a.get("/admin/dashboard").text)["post-draft"] == 2


def test_dashboard_lists_every_draft_newest_first_with_kind_and_author(seeded):
    a, _, _ = seeded
    html = a.get("/admin/dashboard").text
    review = html.split("awaiting review", 1)[1]
    assert titles(review) == ["Editor Draft Page", "Editor Draft Post", "Admin Draft Page"]
    assert "Pub Post" not in review and "Pub Page" not in review
    assert "Editor" in review and "Admin" in review


def test_editor_dashboard_shows_same_review_list(seeded):
    _, e, _ = seeded
    assert len(titles(e.get("/admin/dashboard").text.split("awaiting review", 1)[1])) == 3


@pytest.mark.parametrize("query,expected", [
    ("", {"Pub Page", "Admin Draft Page", "Pub Post", "Editor Draft Post", "Editor Draft Page"}),
    ("kind=post", {"Pub Post", "Editor Draft Post"}),
    ("kind=page", {"Pub Page", "Admin Draft Page", "Editor Draft Page"}),
    ("status=draft", {"Admin Draft Page", "Editor Draft Post", "Editor Draft Page"}),
    ("status=published", {"Pub Page", "Pub Post"}),
    ("kind=page&status=draft", {"Admin Draft Page", "Editor Draft Page"}),
])
def test_filters_by_kind_and_status(seeded, query, expected):
    a, _, _ = seeded
    assert set(titles(a.get(f"/admin/posts?{query}").text)) == expected


def test_filter_by_author_alone_and_combined(seeded):
    a, _, ids = seeded
    editor = ids["editor@example.test"]
    assert set(titles(a.get(f"/admin/posts?author={editor}").text)) == {
        "Editor Draft Post", "Editor Draft Page"}
    assert set(titles(a.get(f"/admin/posts?author={editor}&kind=post&status=draft").text)) == {
        "Editor Draft Post"}
    assert titles(a.get(f"/admin/posts?author={editor}&status=published").text) == []


def test_pages_url_filters_too(seeded):
    a, _, _ = seeded
    assert set(titles(a.get("/admin/pages?kind=post").text)) == {"Pub Post", "Editor Draft Post"}


def test_bad_filter_value_is_refused(seeded):
    a, _, _ = seeded
    assert a.get("/admin/posts?kind=banana").status_code == 400
    assert a.get("/admin/posts?author=x").status_code == 400


def test_filter_form_keeps_selection(seeded):
    a, _, _ = seeded
    html = a.get("/admin/posts?kind=page&status=draft").text
    assert re.search(r'<option value="page" selected', html)
    assert re.search(r'<option value="draft" selected', html)


def test_editor_sees_which_items_they_can_edit(seeded, make_app):
    a, e, _ = seeded
    html = e.get("/admin/posts").text
    rows = {m[0]: m[1] for m in re.findall(
        r"<td>([^<]+)</td>\s*<td>(?:Post|Page)</td>.*?data-editable=\"(yes|no)\"", html, re.S)}
    assert rows["Editor Draft Post"] == "yes" and rows["Admin Draft Page"] == "yes"
    assert rows["Pub Post"] == "no" and rows["Pub Page"] == "no"
    admin_rows = {m[0]: m[1] for m in re.findall(
        r"<td>([^<]+)</td>\s*<td>(?:Post|Page)</td>.*?data-editable=\"(yes|no)\"",
        a.get("/admin/posts").text, re.S)}
    assert admin_rows["Pub Post"] == "yes"   # the Admin may edit with a Correction


def test_anonymous_redirected(client):
    for path in ("/admin/dashboard", "/admin/posts", "/admin/pages", "/admin/posts?kind=post"):
        assert client.get(path, follow_redirects=False).status_code == 303


def test_unpublished_but_ever_published_draft_is_not_editable_for_editor(seeded):
    a, e, _ = seeded
    pid = int(re.search(r"/admin/posts/(\d+)/unpublish", a.get("/admin/posts?status=published&kind=post").text).group(1))
    act(a, "post", pid, "unpublish")
    html = e.get("/admin/posts?kind=post&status=draft").text
    editable = dict(re.findall(r"<td>([^<]+)</td>\s*<td>(?:Post|Page)</td>.*?data-editable=\"(yes|no)\"", html, re.S))
    assert editable["Pub Post"] == "no" and editable["Editor Draft Post"] == "yes"
    assert f"/admin/posts/{pid}/edit" not in e.get("/admin/dashboard").text
