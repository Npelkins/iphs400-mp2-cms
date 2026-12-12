"""Relative links for the admin console, so no page hard-codes a root-absolute URL."""
from __future__ import annotations

import posixpath

from fastapi import Request


def make_rel(request: Request):
    """Return rel(target): the link to an absolute app path, relative to this request's URL."""
    here = request.url.path
    base = here if here.endswith("/") else posixpath.dirname(here)

    def rel(target: str) -> str:
        # Walk to the target's folder, then add its name, so a link never ends in
        # ".." or "." (those resolve to a trailing-slash URL the app doesn't serve).
        folder = posixpath.relpath(posixpath.dirname(target), base or "/")
        name = posixpath.basename(target)
        return name if folder == "." else f"{folder}/{name}"

    return rel


def context(request: Request) -> dict:
    """Jinja context processor: gives every template `rel`."""
    return {"rel": make_rel(request)}
