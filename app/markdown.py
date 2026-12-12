"""The one Markdown renderer. The preview and the static export both call this."""
from __future__ import annotations

import nh3
from markdown_it import MarkdownIt

# Typographer off: «guillemets», accents and early modern spellings stay as typed.
_md = MarkdownIt("commonmark", {"typographer": False}).enable("table")


def render(source: str) -> str:
    """Markdown -> sanitized HTML (scripts, event handlers, javascript: stripped)."""
    return nh3.clean(_md.render(source))
