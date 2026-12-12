"""T03: Publish / Unpublish and the static export of Posts."""
import re
import sqlite3

from app.publish import render_site
from conftest import csrf_from

QUOTE = "«Yo fingí aquello, por escaparme de las riñas de mi señor don Quijote.»"


def create(c, title, body="text", slug=""):
    t = csrf_from(c.get("/admin/posts/new").text)
    r = c.post("/admin/posts/new", data={"title": title, "body": body, "slug": slug,
                                         "csrf_token": t}, follow_redirects=False)
    assert r.status_code == 303
    return max(int(i) for i in re.findall(r"/admin/posts/(\d+)/edit", c.get("/admin/posts").text))


def newest_id_of(c):
    return max(int(i) for i in re.findall(r"/admin/posts/(\d+)/edit", c.get("/admin/posts").text))


def act(c, pid, action):
    t = csrf_from(c.get("/admin/posts/new").text)
    return c.post(f"/admin/posts/{pid}/{action}", data={"csrf_token": t},
                  follow_redirects=False)


def row(make_app, pid):
    with sqlite3.connect(make_app.db_path) as db:
        db.row_factory = sqlite3.Row
        return db.execute("select * from content where id=?", (pid,)).fetchone()


def export(make_app, tmp_path):
    return render_site(tmp_path / "site", make_app.db_path)


# --- Publish / Unpublish ----------------------------------------------------

def test_admin_publishes_and_unpublishes(make_app, client_as):
    a = client_as("admin"); pid = create(a, "One", slug="one")
    assert act(a, pid, "publish").status_code == 303
    r = row(make_app, pid)
    assert r["status"] == "published" and r["first_published_at"]
    first = r["first_published_at"]
    assert act(a, pid, "unpublish").status_code == 303
    r = row(make_app, pid)
    assert r["status"] == "draft" and r["first_published_at"] == first
    act(a, pid, "publish")
    assert row(make_app, pid)["first_published_at"] == first


def test_publish_requires_csrf(make_app, client_as):
    a = client_as("admin"); pid = create(a, "One")
    assert a.post(f"/admin/posts/{pid}/publish").status_code == 403
    assert row(make_app, pid)["status"] == "draft"


def test_editor_cannot_publish_or_unpublish(make_app, client_as):
    a = client_as("admin"); pid = create(a, "One")
    e = client_as("editor")
    assert act(e, pid, "publish").status_code == 403
    assert row(make_app, pid)["status"] == "draft"
    act(a, pid, "publish")
    assert act(e, pid, "unpublish").status_code == 403
    assert row(make_app, pid)["status"] == "published"


def test_editor_sees_no_publish_controls(client_as):
    a = client_as("admin"); create(a, "One")
    assert "/publish" in a.get("/admin/posts").text
    e = client_as("editor")
    assert "/publish" not in e.get("/admin/posts").text
    act(a, newest_id_of(a), "publish")
    assert "/unpublish" in a.get("/admin/posts").text
    assert "/unpublish" not in e.get("/admin/posts").text


def test_banner_after_publish_and_unpublish(client_as):
    a = client_as("admin"); pid = create(a, "One")
    act(a, pid, "publish")
    page = a.get("/admin/posts").text
    assert "cms publish" in page and "cms deploy" in page
    assert "cms deploy" not in a.get("/admin/posts").text  # shown once
    act(a, pid, "unpublish")
    assert "cms deploy" in a.get("/admin/posts").text


# --- locks ------------------------------------------------------------------

def test_slug_locked_after_first_publish_even_unpublished(make_app, client_as):
    a = client_as("admin"); pid = create(a, "One", slug="one")
    act(a, pid, "publish"); act(a, pid, "unpublish")
    t = csrf_from(a.get("/admin/posts/new").text)
    r = a.post(f"/admin/posts/{pid}/edit", data={"title": "One", "body": "", "slug": "other",
               "csrf_token": t}, follow_redirects=False)
    assert r.status_code == 403  # ever-Published is closed to editing (ADR-004)
    assert row(make_app, pid)["slug"] == "one"


def test_editor_cannot_edit_or_delete_after_unpublish(make_app, client_as):
    a = client_as("admin"); pid = create(a, "One")
    act(a, pid, "publish"); act(a, pid, "unpublish")
    e = client_as("editor")
    assert e.get(f"/admin/posts/{pid}/edit").status_code == 403
    assert act(e, pid, "delete").status_code == 403
    assert "/edit" not in e.get("/admin/posts").text


def test_admin_cannot_delete_ever_published_and_slug_stays_taken(make_app, client_as):
    a = client_as("admin"); pid = create(a, "One", slug="one")
    act(a, pid, "publish"); act(a, pid, "unpublish")
    r = act(a, pid, "delete")
    assert r.status_code == 403 and "Unpublished but not deleted" in r.text
    assert row(make_app, pid) is not None
    t = csrf_from(a.get("/admin/posts/new").text)
    dup = a.post("/admin/posts/new", data={"title": "New", "slug": "one", "body": "",
                                           "csrf_token": t})
    assert dup.status_code == 400


# --- export -----------------------------------------------------------------

def test_export_writes_published_post_with_author_and_date(make_app, client_as, tmp_path):
    e = client_as("editor"); pid = create(e, "Ginés habla", QUOTE, slug="gines")
    a = client_as("admin"); act(a, pid, "publish")
    out = export(make_app, tmp_path)
    html = (out / "posts" / "gines.html").read_text()
    assert QUOTE in html
    assert "Editor" in html                      # author's display name, not the publisher
    assert row(make_app, pid)["first_published_at"][:10] in html
    assert 'href="../style.css"' in html and 'href="../index.html"' in html


def test_export_keeps_italics_and_tables_byte_for_byte(make_app, client_as, tmp_path):
    a = client_as("admin")
    body = "*fingí* " + QUOTE + "\n\n| a | b |\n|---|---|\n| «1» | riñas |\n"
    pid = create(a, "Q", body, slug="q"); act(a, pid, "publish")
    html = (export(make_app, tmp_path) / "posts" / "q.html").read_text()
    assert "<em>fingí</em> " + QUOTE in html
    assert "<table>" in html and "<td>«1»</td>" in html and "<td>riñas</td>" in html


def test_pages_are_not_reachable_through_post_routes(make_app, client_as):
    a = client_as("admin"); pid = create(a, "P", slug="p")
    with sqlite3.connect(make_app.db_path) as db:
        db.execute("update content set kind='page' where id=?", (pid,))
    assert act(a, pid, "publish").status_code == 404


def test_export_posts_index_newest_first(make_app, client_as, tmp_path):
    a = client_as("admin")
    ids = [create(a, t, slug=t.lower()) for t in ("Alpha", "Beta")]
    for pid in ids:
        act(a, pid, "publish")
    with sqlite3.connect(make_app.db_path) as db:
        db.execute("update content set first_published_at='2026-01-01T00:00:00+00:00' where slug='alpha'")
        db.execute("update content set first_published_at='2026-02-01T00:00:00+00:00' where slug='beta'")
    html = (export(make_app, tmp_path) / "posts" / "index.html").read_text()
    assert html.index("Beta") < html.index("Alpha")
    assert 'href="beta.html"' in html


def test_drafts_and_unpublished_absent_and_rebuilt_from_scratch(make_app, client_as, tmp_path):
    a = client_as("admin")
    live = create(a, "Live", slug="live"); act(a, live, "publish")
    create(a, "Hidden draft", slug="hidden")
    out = export(make_app, tmp_path)
    assert (out / "posts" / "live.html").exists()
    assert not (out / "posts" / "hidden.html").exists()
    assert "Hidden draft" not in (out / "posts" / "index.html").read_text()
    act(a, live, "unpublish")
    out = export(make_app, tmp_path)
    assert not (out / "posts" / "live.html").exists()
    assert "Live" not in (out / "posts" / "index.html").read_text()


def test_export_has_no_root_absolute_paths(make_app, client_as, tmp_path):
    a = client_as("admin"); pid = create(a, "One", "[x](y.html)", slug="one"); act(a, pid, "publish")
    out = export(make_app, tmp_path)
    for f in out.rglob("*.html"):
        text = f.read_text()
        assert 'href="/' not in text and 'src="/' not in text, f


def test_export_sanitizes(make_app, client_as, tmp_path):
    a = client_as("admin"); pid = create(a, "One", "<script>x</script><img src=x onerror=y>", slug="one")
    act(a, pid, "publish")
    html = (export(make_app, tmp_path) / "posts" / "one.html").read_text()
    assert "<script>x" not in html and "onerror" not in html
