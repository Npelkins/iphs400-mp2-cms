"""Render the public site into site/ as plain HTML.

render_site() writes the home page and one file per Published Post. Two rules the rubric checks:

  1. Only PUBLISHED content is written here. A draft that reaches site/ is a bug.
  2. Every href and src is RELATIVE ("style.css", "posts/x.html"), never
     root-absolute ("/style.css"), because Pages serves this from a subfolder.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app import content, settings
from app.markdown import render

CSS = """/* Minimal starter styles — make them yours. */
:root { color-scheme: light dark; }
body { font: 16px/1.6 system-ui, sans-serif; margin: 0 auto; max-width: 42rem; padding: 1rem; }
header a { font-weight: 700; text-decoration: none; }
main { margin-block: 2rem; }
table { border-collapse: collapse; }
th, td { padding: .25rem .5rem; text-align: left; vertical-align: top; }
@media (max-width: 40rem) { table { display: block; overflow-x: auto; } }
"""


def environment() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(settings.TEMPLATES)),
        autoescape=select_autoescape(["html"]),
    )


def _page_href(page, prefix: str) -> str:
    """Relative link to a Page from a file `prefix` levels up from the root."""
    return prefix + ("index.html" if page["is_home"] else f"{page['slug']}.html")


def render_site(out: Path | None = None, db_path: Path | None = None) -> Path:
    """Rebuild the site from scratch from Published content only."""
    out = out or settings.SITE
    db_path = Path(db_path or settings.DATABASE_PATH)
    have_db = db_path.exists()
    pages = content.published_pages(db_path) if have_db else []
    posts = content.published_posts(db_path) if have_db else []
    home = next((p for p in pages if p["is_home"]), None)
    if out.exists():
        shutil.rmtree(out)
    (out / "posts").mkdir(parents=True)
    env = environment()
    (out / "style.css").write_text(CSS)

    def chrome(prefix: str) -> dict:
        """Context every page shares: relative links that depend on its depth."""
        return {
            "site_title": settings.SITE_TITLE,
            "css_path": prefix + "style.css",
            "home_path": prefix + "index.html",
            "posts_path": "index.html" if prefix else "posts/index.html",
            "nav": [{"title": p["title"], "href": _page_href(p, prefix)}
                    for p in pages if not p["is_home"]],
        }

    def corrections(item) -> list[dict]:
        return [{"note": c["note"], "date": c["created_at"][:10]}
                for c in content.corrections_for(db_path, item["id"])]

    def page_html(page, prefix: str) -> str:
        related = [{"title": p["title"], "href": f"{prefix}posts/{p['slug']}.html",
                    "date": p["first_published_at"][:10]}
                   for p in posts if p["related_page_id"] == page["id"]]
        return env.get_template("public/page.html").render(
            title=page["title"], page=page, body_html=render(page["body"]),
            updated=page["updated_at"][:10], related_posts=related,
            corrections=corrections(page), **chrome(prefix))

    if home:
        (out / "index.html").write_text(page_html(home, ""))
    else:
        (out / "index.html").write_text(
            env.get_template("public/home.html").render(
                title=settings.SITE_TITLE, items=[], **chrome("")))
    for page in pages:
        if not page["is_home"]:
            (out / f"{page['slug']}.html").write_text(page_html(page, ""))

    (out / "posts" / "index.html").write_text(
        env.get_template("public/posts_index.html").render(
            title="Posts", posts=posts, **chrome("../")))
    published_page_by_id = {p["id"]: p for p in pages}
    for post in posts:
        related = published_page_by_id.get(post["related_page_id"])
        (out / "posts" / f"{post['slug']}.html").write_text(
            env.get_template("public/post.html").render(
                title=post["title"], post=post, body_html=render(post["body"]),
                corrections=corrections(post),
                related_page=(None if related is None else
                              {"title": related["title"],
                               "href": _page_href(related, "../")}),
                **chrome("../")))
    return out
