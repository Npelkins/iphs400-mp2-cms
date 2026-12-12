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
"""


def environment() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(settings.TEMPLATES)),
        autoescape=select_autoescape(["html"]),
    )


def render_site(out: Path | None = None, db_path: Path | None = None) -> Path:
    """Rebuild the site from scratch from Published content only."""
    out = out or settings.SITE
    db_path = Path(db_path or settings.DATABASE_PATH)
    posts = content.published_posts(db_path) if db_path.exists() else []
    if out.exists():
        shutil.rmtree(out)
    (out / "posts").mkdir(parents=True)
    env = environment()
    site = {"site_title": settings.SITE_TITLE}
    (out / "style.css").write_text(CSS)
    (out / "index.html").write_text(
        env.get_template("public/home.html").render(
            title=settings.SITE_TITLE, items=[], css_path="style.css",
            home_path="index.html", posts_path="posts/index.html"))
    deep = dict(css_path="../style.css", home_path="../index.html",
                posts_path="index.html", **site)
    (out / "posts" / "index.html").write_text(
        env.get_template("public/posts_index.html").render(
            title="Posts", posts=posts, **deep))
    for post in posts:
        (out / "posts" / f"{post['slug']}.html").write_text(
            env.get_template("public/post.html").render(
                title=post["title"], post=post, body_html=render(post["body"]),
                **deep))
    return out
