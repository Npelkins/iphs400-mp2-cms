"""Users: storage, argon2 hashing, and credential checks."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.db import connect

_hasher = PasswordHasher()
# Verified against when the email is unknown, so timing does not reveal accounts.
_DUMMY_HASH = _hasher.hash("not-a-real-password")


def _norm_email(email: str) -> str:
    return email.strip().lower()


def create_user(db_path: Path, *, email: str, display_name: str,
                password: str, role: str) -> None:
    with connect(db_path) as db:
        db.execute(
            "insert into users (email, display_name, password_hash, role) "
            "values (?, ?, ?, ?)",
            (_norm_email(email), display_name, _hasher.hash(password), role))


def list_users(db_path: Path) -> list[sqlite3.Row]:
    with connect(db_path) as db:
        return db.execute("select id, display_name from users "
                          "order by display_name").fetchall()


def get_user(db_path: Path, user_id: int) -> sqlite3.Row | None:
    with connect(db_path) as db:
        return db.execute("select * from users where id = ?",
                          (user_id,)).fetchone()


def set_active(db_path: Path, email: str, active: bool) -> None:
    with connect(db_path) as db:
        db.execute("update users set active = ? where email = ?",
                   (int(active), _norm_email(email)))


def authenticate(db_path: Path, email: str, password: str) -> sqlite3.Row | None:
    """Return the active user for these credentials, else None (one outcome)."""
    with connect(db_path) as db:
        user = db.execute("select * from users where email = ?",
                          (_norm_email(email),)).fetchone()
    password_hash = user["password_hash"] if user else _DUMMY_HASH
    try:
        ok = _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        ok = False
    return user if (ok and user and user["active"]) else None
