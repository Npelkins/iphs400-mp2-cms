"""SQLite access: one short-lived connection per use, schema created on demand."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
create table if not exists users (
    id integer primary key,
    email text not null unique,
    display_name text not null,
    password_hash text not null,
    role text not null check (role in ('admin', 'editor')),
    active integer not null default 1 check (active in (0, 1)),
    created_at text not null default (strftime('%Y-%m-%d', 'now'))
);
"""


@contextmanager
def connect(path: Path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(SCHEMA)
        yield conn
        conn.commit()
    finally:
        conn.close()
