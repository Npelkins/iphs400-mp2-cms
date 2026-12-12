"""The shared content store (Posts now, Pages in T04)."""
from __future__ import annotations

import re
import sqlite3
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from app.db import connect

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class SlugTaken(Exception):
    pass


def slugify(title: str) -> str:
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class SlugLocked(Exception):
    pass


class InvalidTransition(Exception):
    pass


class CorrectionRequired(Exception):
    pass


def ever_published(item: sqlite3.Row) -> bool:
    return item["first_published_at"] is not None


def can_edit(user: sqlite3.Row, item: sqlite3.Row) -> bool:
    """Anyone may edit an item that was never Published; only the Admin may edit
    anything ever Published, and every such save carries a Correction (ADR-003)."""
    return not ever_published(item) or user["role"] == "admin"


def can_delete(user: sqlite3.Row, item: sqlite3.Row) -> bool:
    if ever_published(item):
        return False
    return user["role"] == "admin" or item["author_id"] == user["id"]


def can_publish(user: sqlite3.Row) -> bool:
    return user["role"] == "admin"


def list_items(db_path: Path, *, kind: str | None = None, status: str | None = None,
               author_id: int | None = None) -> list[sqlite3.Row]:
    """Every item, newest-updated first, optionally filtered (filters combine)."""
    with connect(db_path) as db:
        return db.execute(
            "select c.*, u.display_name as author from content c "
            "join users u on u.id = c.author_id "
            "where (? is null or c.kind = ?) and (? is null or c.status = ?) "
            "and (? is null or c.author_id = ?) "
            "order by c.updated_at desc, c.id desc",
            (kind, kind, status, status, author_id, author_id)).fetchall()


def counts(db_path: Path) -> dict[str, int]:
    """Items per kind and status, e.g. {"post-draft": 1, ...}; zeros included."""
    result = {f"{k}-{s}": 0 for k in ("post", "page") for s in ("draft", "published")}
    with connect(db_path) as db:
        for row in db.execute("select kind, status, count(*) as n from content "
                              "group by kind, status"):
            result[f"{row['kind']}-{row['status']}"] = row["n"]
    return result


def get_by_slug(db_path: Path, slug: str) -> sqlite3.Row | None:
    with connect(db_path) as db:
        return db.execute("select * from content where slug = ?", (slug,)).fetchone()


def get_item(db_path: Path, item_id: int) -> sqlite3.Row | None:
    with connect(db_path) as db:
        return db.execute("select * from content where id = ?", (item_id,)).fetchone()


def _save(db, sql: str, params: tuple) -> None:
    try:
        db.execute(sql, params)
    except sqlite3.IntegrityError as exc:
        if "content.slug" in str(exc):
            raise SlugTaken from exc
        raise


def _clear_other_homes(db, item_id: int) -> None:
    """Only a Published Page may displace the home, so callers check that first."""
    db.execute("update content set is_home = 0 where is_home = 1 and id != ?",
               (item_id,))


def create_item(db_path: Path, *, kind: str, title: str, slug: str, body: str,
                author_id: int, nav_order: int = 0, is_home: bool = False,
                related_page_id: int | None = None) -> None:
    now = _now()
    with connect(db_path) as db:
        cur = db.cursor()
        _save(cur, "insert into content (kind, title, slug, body, author_id, "
                   "nav_order, is_home, related_page_id, created_at, updated_at) "
                   "values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
              (kind, title, slug, body, author_id, nav_order, int(is_home),
               related_page_id, now, now))
        # A new item is a Draft, and only a Published Page displaces the home.


def update_item(db_path: Path, item_id: int, *, title: str, slug: str, body: str,
                nav_order: int = 0, is_home: bool = False,
                related_page_id: int | None = None,
                correction: str = "") -> None:
    note = " ".join(correction.split())[:300]  # one line, capped
    with connect(db_path) as db:
        current = db.execute("select * from content where id = ?",
                             (item_id,)).fetchone()
        if ever_published(current):
            if slug != current["slug"]:
                raise SlugLocked
            if not note:
                raise CorrectionRequired
        _save(db, "update content set title = ?, slug = ?, body = ?, nav_order = ?, "
                  "is_home = ?, related_page_id = ?, updated_at = ? where id = ?",
              (title, slug, body, nav_order, int(is_home), related_page_id,
               _now(), item_id))
        if note and ever_published(current):
            db.execute("insert into corrections (content_id, note, created_at) "
                       "values (?, ?, ?)", (item_id, note, _now()))
        if is_home and current["status"] == "published":
            _clear_other_homes(db, item_id)


def corrections_for(db_path: Path, item_id: int) -> list[sqlite3.Row]:
    """An item's Corrections, newest first."""
    with connect(db_path) as db:
        return db.execute("select * from corrections where content_id = ? "
                          "order by created_at desc, id desc", (item_id,)).fetchall()


def pages(db_path: Path) -> list[sqlite3.Row]:
    with connect(db_path) as db:
        return db.execute("select * from content where kind = 'page' "
                          "order by title").fetchall()


def posts_naming(db_path: Path, page_id: int) -> int:
    with connect(db_path) as db:
        return db.execute("select count(*) from content where related_page_id = ?",
                          (page_id,)).fetchone()[0]


def delete_item(db_path: Path, item_id: int) -> None:
    with connect(db_path) as db:
        db.execute("delete from content where id = ?", (item_id,))


def publish(db_path: Path, item_id: int) -> None:
    """Draft -> Published. The first Publish records first_published_at for good."""
    with connect(db_path) as db:
        cur = db.execute(
            "update content set status = 'published', "
            "first_published_at = coalesce(first_published_at, ?) "
            "where id = ? and status = 'draft'", (_now(), item_id))
        if cur.rowcount != 1:
            raise InvalidTransition
        if db.execute("select is_home from content where id = ?",
                      (item_id,)).fetchone()["is_home"]:
            _clear_other_homes(db, item_id)


def unpublish(db_path: Path, item_id: int) -> None:
    """Published -> Draft. first_published_at is never cleared."""
    with connect(db_path) as db:
        cur = db.execute("update content set status = 'draft' "
                         "where id = ? and status = 'published'", (item_id,))
        if cur.rowcount != 1:
            raise InvalidTransition


def published_posts(db_path: Path) -> list[sqlite3.Row]:
    """Published Posts for the export, newest first-published first."""
    with connect(db_path) as db:
        return db.execute(
            "select c.*, u.display_name as author from content c "
            "join users u on u.id = c.author_id "
            "where c.kind = 'post' and c.status = 'published' "
            "order by c.first_published_at desc, c.id desc").fetchall()


def published_pages(db_path: Path) -> list[sqlite3.Row]:
    """Published Pages for the export; nav order, then title."""
    with connect(db_path) as db:
        rows = db.execute("select * from content where kind = 'page' and "
                          "status = 'published'").fetchall()
    # Sorted here, not in SQL, so accented and mixed-case titles break ties sensibly.
    return sorted(rows, key=lambda r: (r["nav_order"], slugify(r["title"])))


def get_page(db_path: Path, page_id: int) -> sqlite3.Row | None:
    with connect(db_path) as db:
        return db.execute("select * from content where id = ? and kind = 'page'",
                          (page_id,)).fetchone()
