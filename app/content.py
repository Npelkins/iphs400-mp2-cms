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


def can_edit(item: sqlite3.Row) -> bool:
    """Any writer may edit a Draft that was never Published."""
    return not item["ever_published"]


def can_delete(user: sqlite3.Row, item: sqlite3.Row) -> bool:
    if item["ever_published"]:
        return False
    return user["role"] == "admin" or item["author_id"] == user["id"]


def list_items(db_path: Path) -> list[sqlite3.Row]:
    with connect(db_path) as db:
        return db.execute(
            "select c.*, u.display_name as author from content c "
            "join users u on u.id = c.author_id order by c.updated_at desc, c.id desc"
        ).fetchall()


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


def create_item(db_path: Path, *, kind: str, title: str, slug: str, body: str,
                author_id: int) -> None:
    now = _now()
    with connect(db_path) as db:
        _save(db, "insert into content (kind, title, slug, body, author_id, "
                  "created_at, updated_at) values (?, ?, ?, ?, ?, ?, ?)",
              (kind, title, slug, body, author_id, now, now))


def update_item(db_path: Path, item_id: int, *, title: str, slug: str,
                body: str) -> None:
    with connect(db_path) as db:
        _save(db, "update content set title = ?, slug = ?, body = ?, updated_at = ? "
                  "where id = ?", (title, slug, body, _now(), item_id))


def delete_item(db_path: Path, item_id: int) -> None:
    with connect(db_path) as db:
        db.execute("delete from content where id = ?", (item_id,))
