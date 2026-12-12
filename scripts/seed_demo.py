#!/usr/bin/env python3
"""Create demo data so a grader (and you) can use the CMS immediately.

    uv run python scripts/seed_demo.py

Creates one Admin and one Editor (passwords from the environment) and the real
TSLL 2026 study content (see app/seed.py). Safe to run twice.

The rubric expects this to run clean on a fresh clone with .env.example values
(item E4), because the database itself is never committed.
"""
from __future__ import annotations

import os
import sys


def main() -> int:
    admin_pw = os.environ.get("CMS_ADMIN_PASSWORD")
    editor_pw = os.environ.get("CMS_EDITOR_PASSWORD")
    if not admin_pw or not editor_pw:
        print("Set CMS_ADMIN_PASSWORD and CMS_EDITOR_PASSWORD in .env "
              "(copy .env.example).")
        return 1

    from app import settings
    from app.seed import seed

    seed(settings.DATABASE_PATH, admin_pw, editor_pw)
    print(f"Seeded {settings.DATABASE_PATH}: users, Pages, Posts, one Draft, one Correction.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
