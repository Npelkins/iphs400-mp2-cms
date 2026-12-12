"""T05: Corrections on anything ever Published (ADR-003)."""
import re
import sqlite3

from app.publish import render_site
from conftest import csrf_from
from test_t04_pages import act, make, publish, row, export


def edit(c, kind, pid, **data):
    path = f"/admin/{kind}s/{pid}/edit"
    base = {"title": "T", "slug": "", "body": "b", "nav_order": "0",
            "related_page_id": ""}
    form = csrf_from(c.get("/admin/pages/new").text)
    return c.post(path, data={**base, **data, "csrf_token": form}, follow_redirects=False)


def published_page(a, **kw):
    pid = make(a, "page", "Sancho", "sancho", kw.pop("body", "Scene II.10"), **kw)
    publish(a, "page", pid)
    return pid


def test_edit_without_correction_refused_for_any_field(make_app, client_as):
    a = client_as("admin"); pid = published_page(a)
    for change in ({"body": "new"}, {"nav_order": "5"}, {"title": "Other"}, {}):
        r = edit(a, "page", pid, slug="sancho", **change)
        assert r.status_code == 400 and "Correction" in r.text, change
    assert row(make_app, pid)["body"] == "Scene II.10"


def test_related_page_change_needs_correction(make_app, client_as):
    a = client_as("admin"); page = published_page(a)
    post = make(a, "post", "P", "p"); publish(a, "post", post)
    r = edit(a, "post", post, slug="p", related_page_id=str(page))
    assert r.status_code == 400 and "Correction" in r.text
    assert row(make_app, post)["related_page_id"] is None


def test_edit_with_correction_stores_note_and_date(make_app, client_as):
    a = client_as("admin"); pid = published_page(a)
    r = edit(a, "page", pid, slug="sancho", body="new", correction="Typo fixed")
    assert r.status_code == 303
    with sqlite3.connect(make_app.db_path) as db:
        note, date = db.execute("select note, created_at from corrections where content_id=?", (pid,)).fetchone()
    assert note == "Typo fixed" and re.match(r"\d{4}-\d{2}-\d{2}T", date)
    assert row(make_app, pid)["body"] == "new"


def test_blank_note_is_refused(client_as):
    a = client_as("admin"); pid = published_page(a)
    assert edit(a, "page", pid, slug="sancho", correction="   ").status_code == 400


def test_unpublish_edit_republish_needs_correction_at_the_edit(make_app, client_as):
    a = client_as("admin"); pid = published_page(a)
    act(a, "page", pid, "unpublish")
    assert edit(a, "page", pid, slug="sancho", body="x").status_code == 400
    assert edit(a, "page", pid, slug="sancho", body="x", correction="Reworded").status_code == 303
    publish(a, "page", pid)


def test_never_published_draft_needs_no_correction(client_as):
    a = client_as("admin"); pid = make(a, "page", "D", "d")
    assert edit(a, "page", pid, slug="d", body="x").status_code == 303


def test_correction_field_only_on_ever_published_edit_form(client_as):
    a = client_as("admin")
    draft = make(a, "page", "D", "d")
    assert 'name="correction"' not in a.get(f"/admin/pages/{draft}/edit").text
    assert 'name="correction"' not in a.get("/admin/pages/new").text
    pub = published_page(a)
    assert 'name="correction"' in a.get(f"/admin/pages/{pub}/edit").text
    act(a, "page", pub, "unpublish")
    assert 'name="correction"' in a.get(f"/admin/pages/{pub}/edit").text


def test_editor_still_blocked_from_ever_published(client_as):
    a = client_as("admin"); pid = published_page(a)
    e = client_as("editor")
    assert e.get(f"/admin/pages/{pid}/edit").status_code == 403
    assert edit(e, "page", pid, slug="sancho", correction="x").status_code == 403


def test_slug_stays_locked_with_a_correction(make_app, client_as):
    a = client_as("admin"); pid = published_page(a)
    assert edit(a, "page", pid, slug="other", correction="x").status_code == 400
    assert row(make_app, pid)["slug"] == "sancho"


def test_sancho_reference_corrected_on_exported_page(make_app, client_as, tmp_path):
    a = client_as("admin")
    pid = published_page(a, body="Sancho, chapter II.10")
    assert "II.10" in (export(make_app, tmp_path) / "sancho.html").read_text()
    r = edit(a, "page", pid, title="Sancho", slug="sancho",
             body="Sancho, II.33, about the II.10 ruse",
             correction="Chapter reference corrected to II.33, about the II.10 ruse")
    assert r.status_code == 303
    html = (export(make_app, tmp_path) / "sancho.html").read_text()
    date = row(make_app, pid)["updated_at"][:10]
    assert "II.33, about the II.10 ruse" in html
    assert f"<time>{date}</time>: Chapter reference corrected" in html


def test_corrections_listed_newest_first_on_pages_and_posts(make_app, client_as, tmp_path):
    a = client_as("admin")
    page = published_page(a); post = make(a, "post", "Follow", "follow"); publish(a, "post", post)
    for kind, pid, slug in (("page", page, "sancho"), ("post", post, "follow")):
        edit(a, kind, pid, slug=slug, correction="First fix")
        edit(a, kind, pid, slug=slug, correction="Second fix")
    out = export(make_app, tmp_path)
    for f in ("sancho.html", "posts/follow.html"):
        html = (out / f).read_text()
        assert html.index("Second fix") < html.index("First fix"), f


def test_item_without_corrections_shows_no_section(make_app, client_as, tmp_path):
    a = client_as("admin"); published_page(a)
    assert "Corrections" not in (export(make_app, tmp_path) / "sancho.html").read_text()


def test_note_on_a_never_published_draft_is_not_stored(make_app, client_as):
    a = client_as("admin"); pid = make(a, "page", "D", "d")
    assert edit(a, "page", pid, slug="d", correction="sneaky").status_code == 303
    assert not content_corrections(make_app, pid)


def test_note_is_one_line(make_app, client_as):
    a = client_as("admin"); pid = published_page(a)
    edit(a, "page", pid, slug="sancho", correction="line one\n\nline two")
    assert content_corrections(make_app, pid) == [("line one line two",)]


def test_unpublishing_the_home_page_falls_back_to_default_home(make_app, client_as, tmp_path):
    a = client_as("admin")
    pid = make(a, "page", "Main", "main", "The finding.", is_home="on"); publish(a, "page", pid)
    assert "The finding." in (export(make_app, tmp_path) / "index.html").read_text()
    act(a, "page", pid, "unpublish")
    assert "The finding." not in (export(make_app, tmp_path) / "index.html").read_text()


def content_corrections(make_app, pid):
    with sqlite3.connect(make_app.db_path) as db:
        return db.execute("select note from corrections where content_id=?", (pid,)).fetchall()
