#!/usr/bin/env python3
"""Check Phase 3 (grill, spec, tickets) against the rubric, chunk by chunk.

    python3 scripts/pipeline_check.py               # rubric chunks
    python3 scripts/pipeline_check.py --decisions   # + spec vs notes/grill-prep.md

  1. grill-transcript  a transcript in docs/transcripts/ runs /grill-with-docs (S1.3)
  2. glossary          CONTEXT.md has >= 8 terms, counting client-domain ones apart
                       from generic CMS words (S1.2: 2 pts at >= 8, 1 pt at 4-7)
  3. spec              exactly one `spec` issue covering problem, users, the 7
                       capabilities, and out of scope (S1.4)
  4. tickets           7-9 `ticket` issues; >= 90% have acceptance criteria and a
                       "Blocked by" line (S1.5, B2)
  5. spec-first        the spec was created before every ticket (B1)

Reads GitHub through `gh`. Changes nothing. Exit 0 when every chunk passes.
It checks structure only; whether the spec says what *you* decided is yours to read.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Generic CMS vocabulary: allowed in CONTEXT.md, but S1.2 counts terms specific
# to the client's domain, so these are reported separately.
GENERIC = {
    "post", "page", "slug", "draft", "published", "publish", "publishing", "role",
    "admin", "administrator", "editor", "user", "author", "content", "content type",
    "dashboard", "admin console", "navigation", "nav", "menu", "markdown", "preview",
    "permalink", "status", "site", "public site", "static site", "export", "login",
    "session", "password", "capability", "permission", "taxonomy", "theme", "template",
}

CAPABILITIES = {  # manual 3.3, as keywords a spec in any wording should still contain
    "login": r"log ?in|sign ?in",
    "roles": r"\brole",
    "posts": r"\bposts?\b",
    "pages": r"\bpages?\b",
    "admin console": r"dashboard|admin console|content list",
    "markdown": r"markdown|sanitiz",
    "publish": r"publish",
}


def gh_issues(label: str) -> list[dict]:
    out = subprocess.run(
        ["gh", "issue", "list", "--label", label, "--state", "all", "--limit", "100",
         "--json", "number,title,body,createdAt"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if out.returncode != 0:
        raise AssertionError(f"gh failed: {out.stderr.strip()}")
    return json.loads(out.stdout)


def check_grill_transcript() -> str:
    # A typed command is the first line of a "## User" turn (see save_transcript.py);
    # a transcript that only mentions /grill-with-docs in prose does not count.
    typed = re.compile(r"^## User\b.*\n\n/grill-with-docs\b", re.M)
    hits = [p.name for p in sorted((ROOT / "docs" / "transcripts").glob("*.md"))
            if typed.search(p.read_text(errors="ignore"))]
    assert hits, "no transcript contains /grill-with-docs yet (it is saved when the grill session exits)"
    return hits[-1]


def check_glossary() -> str:
    text = (ROOT / "CONTEXT.md").read_text()
    terms = re.findall(r"^\*\*(.+?)\*\*:?\s*$", text, re.M)
    client = [t for t in terms if t.strip().lower() not in GENERIC]
    generic = len(terms) - len(client)
    assert len(client) >= 8, (
        f"{len(client)} client-domain term(s) (+{generic} generic); need >= 8"
        + (f": {', '.join(client)}" if client else "")
    )
    return f"{len(client)} client-domain terms (+{generic} generic)"


def check_spec() -> str:
    specs = gh_issues("spec")
    assert specs, "no issue labelled `spec` yet (run /to-spec)"
    assert len(specs) == 1, f"{len(specs)} spec issues; the rubric expects one"
    body = specs[0]["body"].lower()
    missing = [part for part, pat in [("problem", r"problem"), ("users", r"\busers?\b|actors?"),
                                      ("out of scope", r"out[- ]of[- ]scope")]
               if not re.search(pat, body)]
    caps = [c for c, pat in CAPABILITIES.items() if not re.search(pat, body)]
    if caps:
        missing.append("capabilities not mentioned: " + ", ".join(caps))
    assert not missing, f"#{specs[0]['number']} lacks: " + "; ".join(missing)
    return f"#{specs[0]['number']} {specs[0]['title']}"


def check_tickets() -> str:
    tickets = gh_issues("ticket")
    assert tickets, "no issues labelled `ticket` yet (run /to-tickets)"
    good = [t for t in tickets
            if re.search(r"acceptance criteria", t["body"], re.I)
            and re.search(r"blocked by", t["body"], re.I)]
    bad = sorted(t["number"] for t in tickets if t not in good)
    share = len(good) / len(tickets)
    problems = []
    if not 7 <= len(tickets) <= 9:
        problems.append(f"{len(tickets)} tickets; rubric wants 7-9")
    if share < 0.9:
        problems.append(f"{share:.0%} have acceptance criteria + Blocked by; "
                        f"fix #{', #'.join(map(str, bad))}")
    assert not problems, "; ".join(problems)
    return f"{len(tickets)} tickets, {share:.0%} complete"


def check_spec_first() -> str:
    specs, tickets = gh_issues("spec"), gh_issues("ticket")
    assert specs and tickets, "needs both a spec and tickets"
    spec_at = min(s["createdAt"] for s in specs)
    early = sorted(t["number"] for t in tickets if t["createdAt"] <= spec_at)
    assert not early, f"tickets created before the spec: #{', #'.join(map(str, early))}"
    return "spec predates every ticket"


# Decisions from notes/grill-prep.md. `--decisions` reports which ones the spec
# mentions. Informational only: the grill may change a decision, and the spec
# may word it differently. A "?" means "read the spec for this one".
DECISIONS = [
    ("one admin only (Q4)", r"only (one )?admin|single admin|sole admin|one admin"),
    ("editor drafts only, cannot publish (Q2, Q20)", r"editor[^.]*(cannot|can't|may not|not able to)[^.]*publish|only (the )?admin[^.]*publish"),
    ("editor cannot edit published content (Q29)", r"editor[^.]*(cannot|can't|may not)[^.]*(edit|change)[^.]*published|published[^.]*admin[- ]only"),
    ("unpublish returns to draft (Q13)", r"unpublish"),
    ("visible correction note (Q12)", r"correction"),
    ("slugs unique site-wide (Q28)", r"slug[^.]*unique|unique[^.]*slug"),
    ("slugs locked once published (Q14)", r"slug[^.]*(lock|immutable|cannot be changed|fixed|frozen)"),
    ("pages show last-updated date (Q8)", r"last[- ]updated"),
    ("one page per scene (Q6)", r"scene"),
    ("drafts awaiting review on dashboard (Q3)", r"dashboard[^.]*(draft|review)|(draft|review)[^.]*dashboard"),
    ("accents and guillemets preserved (Q15)", r"accent|guillemet|diacritic|unicode|utf-?8"),
    ("out of scope: search (Q22)", r"search"),
    ("out of scope: reader comments (Q22)", r"comment"),
    ("out of scope: reader accounts (Q22)", r"reader account|public account|account"),
    ("out of scope: rewrite dataset (Q22)", r"dataset|raw rewrites|48 rewrites"),
]


def report_decisions() -> None:
    specs = gh_issues("spec")
    if not specs:
        print("decisions: no spec issue yet")
        return
    body = specs[0]["body"].lower()
    print(f"\nDecisions from notes/grill-prep.md vs spec #{specs[0]['number']}:")
    for label, pat in DECISIONS:
        print(f"  {'yes' if re.search(pat, body) else '?  '}  {label}")


CHUNKS = [
    ("grill-transcript", check_grill_transcript),
    ("glossary", check_glossary),
    ("spec", check_spec),
    ("tickets", check_tickets),
    ("spec-first", check_spec_first),
]


def main() -> int:
    failed = 0
    for name, check in CHUNKS:
        try:
            print(f"PASS  {name:<17} {check()}")
        except AssertionError as exc:
            failed += 1
            print(f"TODO  {name:<17} {exc}")
    print(f"\n{len(CHUNKS) - failed}/{len(CHUNKS)} chunks done")
    if "--decisions" in sys.argv[1:]:
        report_decisions()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
