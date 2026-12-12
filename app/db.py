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

-- At most one Admin, ever (the handover demotes before it promotes).
create unique index if not exists one_admin on users (role) where role = 'admin';

create table if not exists content (
    id integer primary key,
    kind text not null check (kind in ('post', 'page')),
    title text not null,
    slug text not null unique,
    body text not null default '',
    status text not null default 'draft' check (status in ('draft', 'published')),
    nav_order integer not null default 0,           -- Pages
    is_home integer not null default 0 check (is_home in (0, 1)),  -- Pages; at most one
    related_page_id integer references content (id),  -- Posts; optional
    first_published_at text,  -- null until first Published; "ever Published" means set
    author_id integer not null references users (id),
    created_at text not null,
    updated_at text not null
);

create table if not exists corrections (
    id integer primary key,
    content_id integer not null references content (id),
    note text not null,
    created_at text not null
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
