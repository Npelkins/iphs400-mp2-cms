#!/usr/bin/env python3
"""Create demo data so a grader (and you) can use the CMS immediately.

    uv run python scripts/seed_demo.py

T00 has nothing to seed. As you build content types, extend this so it creates:
  - one admin and one editor (passwords read from .env, never hard-coded)
  - a few posts and pages, at least one draft and one published

The rubric expects this to run clean on a fresh clone with .env.example values
(item E4), because the database itself is never committed.
"""
from __future__ import annotations

import os
import sqlite3
import sys


def main() -> int:
    admin_pw = os.environ.get("CMS_ADMIN_PASSWORD")
    editor_pw = os.environ.get("CMS_EDITOR_PASSWORD")
    if not admin_pw or not editor_pw:
        print("Set CMS_ADMIN_PASSWORD and CMS_EDITOR_PASSWORD in .env "
              "(copy .env.example).")
        return 1

    from app import settings
    from app.db import connect
    from app.users import create_user

    with connect(settings.DATABASE_PATH):
        pass  # creates the schema on a fresh clone
    for email, name, pw, role in (
        ("admin@example.test", "Admin", admin_pw, "admin"),
        ("editor@example.test", "Editor", editor_pw, "editor"),
    ):
        try:
            create_user(settings.DATABASE_PATH, email=email, display_name=name,
                        password=pw, role=role)
            print(f"Created {role}: {email}")
        except sqlite3.IntegrityError:
            print(f"Already exists: {email}")
    print("No content types exist yet; later tickets extend this script.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
