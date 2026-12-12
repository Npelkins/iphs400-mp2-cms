"""T04: Pages, nav, home page and Related pages."""
import re
import sqlite3

from app.publish import render_site
from conftest import csrf_from


def newest_id(c):
    return max(int(i) for i in re.findall(r"/admin/(?:posts|pages)/(\d+)/edit",
                                          c.get("/admin/posts").text))


def make(c, kind, title, slug="", body="text", **extra):
    path = f"/admin/{kind}s/new"
    data = {"title": title, "slug": slug, "body": body,
            "csrf_token": csrf_from(c.get(path).text), **extra}
    r = c.post(path, data=data, follow_redirects=False)
    assert r.status_code == 303, r.text
    return newest_id(c)


def act(c, kind, pid, action):
    t = csrf_from(c.get("/admin/pages/new").text)
    return c.post(f"/admin/{kind}s/{pid}/{action}", data={"csrf_token": t},
                  follow_redirects=False)


def publish(c, kind, pid):
    assert act(c, kind, pid, "publish").status_code == 303


def row(make_app, pid):
    with sqlite3.connect(make_app.db_path) as db:
        db.row_factory = sqlite3.Row
        return db.execute("select * from content where id=?", (pid,)).fetchone()


def export(make_app, tmp_path):
    return render_site(tmp_path / "site", make_app.db_path)


def test_page_created_with_nav_order_and_no_author_on_export(make_app, client_as, tmp_path):
    e = client_as("editor"); a = client_as("admin")
    pid = make(e, "page", "Canario", "canario", nav_order="3")
    assert row(make_app, pid)["kind"] == "page" and row(make_app, pid)["nav_order"] == 3
    publish(a, "page", pid)
    html = (export(make_app, tmp_path) / "canario.html").read_text()
    assert "Last updated" in html and row(make_app, pid)["updated_at"][:10] in html
    assert "Editor" not in html and "By " not in html


def test_slug_unique_across_posts_and_pages(client_as):
    a = client_as("admin"); make(a, "post", "One", "same")
    t = csrf_from(a.get("/admin/pages/new").text)
    r = a.post("/admin/pages/new", data={"title": "Two", "slug": "same", "body": "",
                                         "csrf_token": t})
    assert r.status_code == 400 and "already used" in r.text


def test_page_rules_same_as_posts(make_app, client_as):
    a = client_as("admin"); e = client_as("editor")
    pid = make(a, "page", "P", "p")
    assert act(e, "page", pid, "publish").status_code == 403
    assert act(e, "page", pid, "delete").status_code == 403       # not the Editor's own
    publish(a, "page", pid); act(a, "page", pid, "unpublish")
    assert e.get(f"/admin/pages/{pid}/edit").status_code == 403
    assert act(a, "page", pid, "delete").status_code == 403
    mine = make(e, "page", "Mine", "mine")
    assert act(e, "page", mine, "delete").status_code == 303


def test_wrong_section_is_404(client_as):
    a = client_as("admin"); pid = make(a, "page", "P", "p")
    assert a.get(f"/admin/posts/{pid}/edit").status_code == 404


def test_only_a_published_page_displaces_the_home(make_app, client_as, tmp_path):
    a = client_as("admin")
    one = make(a, "page", "One", "one", "first home", is_home="on"); publish(a, "page", one)
    two = make(a, "page", "Two", "two", "second home", is_home="on")   # still a Draft
    assert row(make_app, one)["is_home"] == 1
    assert "first home" in (export(make_app, tmp_path) / "index.html").read_text()
    publish(a, "page", two)
    assert row(make_app, one)["is_home"] == 0 and row(make_app, two)["is_home"] == 1
    assert "second home" in (export(make_app, tmp_path) / "index.html").read_text()


def test_home_page_written_at_index_and_nav_order(make_app, client_as, tmp_path):
    a = client_as("admin")
    home = make(a, "page", "Main finding", "main", "The finding.", is_home="on")
    z = make(a, "page", "Zeta", "zeta", nav_order="1")
    b = make(a, "page", "Beta", "beta", nav_order="2")
    al = make(a, "page", "Alpha", "alpha", nav_order="2")
    hidden = make(a, "page", "Hidden", "hidden", nav_order="0")
    for pid in (home, z, b, al):
        publish(a, "page", pid)
    out = export(make_app, tmp_path)
    index = (out / "index.html").read_text()
    assert "The finding." in index
    assert not (out / "hidden.html").exists() and "Hidden" not in index
    nav = re.search(r"<nav>(.*?)</nav>", index, re.S).group(1)
    assert nav.index("Zeta") < nav.index("Alpha") < nav.index("Beta") < nav.index("Posts")
    assert "Main finding" not in nav
    assert 'href="zeta.html"' in nav and 'href="posts/index.html"' in nav
    deep = (make_app.db_path.parent / "site" / "posts" / "index.html").read_text()
    assert 'href="../zeta.html"' in deep and 'href="index.html"' in deep
    assert 'href="../index.html"' in deep      # site title links home


def test_nav_ties_break_by_title_ignoring_accents_and_case(make_app, client_as, tmp_path):
    a = client_as("admin")
    for title, slug in (("Zeta", "zeta"), ("Ética", "etica"), ("beta", "beta")):
        publish(a, "page", make(a, "page", title, slug, nav_order="1"))
    nav = re.search(r"<nav>(.*?)</nav>", (export(make_app, tmp_path) / "zeta.html").read_text(), re.S).group(1)
    assert nav.index("beta") < nav.index("Ética") < nav.index("Zeta")


def test_no_home_page_still_exports_default_home(make_app, tmp_path):
    assert (export(make_app, tmp_path) / "index.html").exists()


def test_related_page_lists_published_posts_newest_first(make_app, client_as, tmp_path):
    a = client_as("admin")
    page = make(a, "page", "Sancho", "sancho"); publish(a, "page", page)
    p1 = make(a, "post", "First", "first", related_page_id=str(page))
    p2 = make(a, "post", "Second", "second", related_page_id=str(page))
    make(a, "post", "Draft one", "draft-one", related_page_id=str(page))
    other = make(a, "post", "Unrelated", "unrelated")
    for pid in (p1, p2, other):
        publish(a, "post", pid)
    with sqlite3.connect(make_app.db_path) as db:
        db.execute("update content set first_published_at='2026-01-01T00:00:00+00:00' where slug='first'")
        db.execute("update content set first_published_at='2026-02-01T00:00:00+00:00' where slug='second'")
    html = (export(make_app, tmp_path) / "sancho.html").read_text()
    assert html.index("Second") < html.index("First")
    assert "Draft one" not in html and "Unrelated" not in html
    assert 'href="posts/second.html"' in html


def test_post_links_to_related_page_only_when_published(make_app, client_as, tmp_path):
    a = client_as("admin")
    page = make(a, "page", "Sancho", "sancho")
    post = make(a, "post", "Follow", "follow", related_page_id=str(page)); publish(a, "post", post)
    assert 'href="../sancho.html"' not in (export(make_app, tmp_path) / "posts" / "follow.html").read_text()
    publish(a, "page", page)
    assert 'href="../sancho.html"' in (export(make_app, tmp_path) / "posts" / "follow.html").read_text()


def test_related_page_must_be_a_page(client_as):
    a = client_as("admin"); post = make(a, "post", "P", "p")
    t = csrf_from(a.get("/admin/posts/new").text)
    r = a.post("/admin/posts/new", data={"title": "Q", "slug": "q", "body": "",
                                         "related_page_id": str(post), "csrf_token": t})
    assert r.status_code == 400


def test_cannot_delete_page_named_by_posts(make_app, client_as):
    a = client_as("admin")
    page = make(a, "page", "Sancho", "sancho")
    make(a, "post", "A", "a", related_page_id=str(page))
    make(a, "post", "B", "b", related_page_id=str(page))
    r = act(a, "page", page, "delete")
    assert r.status_code == 403 and "2 Posts" in r.text
    assert row(make_app, page) is not None


def test_unpublished_page_absent_and_site_rebuilt(make_app, client_as, tmp_path):
    a = client_as("admin"); pid = make(a, "page", "Gone", "gone"); publish(a, "page", pid)
    assert (export(make_app, tmp_path) / "gone.html").exists()
    act(a, "page", pid, "unpublish")
    out = export(make_app, tmp_path)
    assert not (out / "gone.html").exists() and "Gone" not in (out / "index.html").read_text()


def test_no_root_absolute_links(make_app, client_as, tmp_path):
    a = client_as("admin")
    page = make(a, "page", "Home", "home", is_home="on"); publish(a, "page", page)
    p = make(a, "page", "Sancho", "sancho"); publish(a, "page", p)
    post = make(a, "post", "F", "f", related_page_id=str(p)); publish(a, "post", post)
    for f in export(make_app, tmp_path).rglob("*.html"):
        t = f.read_text()
        assert 'href="/' not in t and 'src="/' not in t, f


def test_forms_show_page_and_post_fields(client_as):
    a = client_as("admin"); make(a, "page", "Sancho", "sancho")
    assert 'name="nav_order"' in a.get("/admin/pages/new").text
    assert 'name="is_home"' in a.get("/admin/pages/new").text
    post_form = a.get("/admin/posts/new").text
    assert 'name="related_page_id"' in post_form and "Sancho" in post_form
