#!/usr/bin/env python3
"""Check the human-written notes (handoff 03, "Next" item 2) chunk by chunk.

    python3 scripts/notes_check.py

Checks structure only: that each answer slot is filled in. It never judges the
writing, and it never writes any. The chunks, in the order to do them:
  1. field-notes   notes/cms-field-notes.md: 6 tasks ticked, >=5 observations (S1.1)
  2. client-brief  notes/client-brief.md: client named, all 5 questions answered
  3. budget-plan   notes/token-budget-plan.md: 4 estimates and 3 answers filled in
  4. budget-order  the budget plan is committed before any T0N commit (B7a)
Exit 0 when every chunk passes.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMENT = re.compile(r"<!--.*?-->", re.S)


def read(rel: str) -> str:
    path = ROOT / rel
    if not path.exists():
        raise AssertionError(f"{rel} is missing")
    return COMMENT.sub("", path.read_text())


def sections(text: str) -> dict[str, str]:
    """Map each '## heading' to the text under it."""
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def check_field_notes() -> str:
    secs = sections(read("notes/cms-field-notes.md"))
    tasks = secs.get("Tasks done", "")
    open_tasks = re.findall(r"^- \[ \] (\d)", tasks, re.M)
    obs = [b for b in re.findall(r"^- (.*)$", secs.get("Observations", ""), re.M) if b.strip()]
    problems = []
    if open_tasks:
        problems.append(f"tasks not ticked: {', '.join(open_tasks)}")
    if len(obs) < 5:
        problems.append(f"{len(obs)}/5 observations")
    assert not problems, "; ".join(problems)
    return f"6/6 tasks, {len(obs)} observations"


def check_client_brief() -> str:
    text = read("notes/client-brief.md")
    client = re.search(r"^\*\*Client:\*\*[ \t]*(.*)$", text, re.M)
    secs = sections(text)
    empty = [h for h, body in secs.items() if not body]
    problems = []
    if not client or not client.group(1).strip():
        problems.append("client not named")
    if len(secs) < 5:
        problems.append(f"only {len(secs)}/5 question headings")
    if empty:
        problems.append(f"{len(empty)} question(s) unanswered")
    assert not problems, "; ".join(problems)
    return f"client: {client.group(1).strip()}"


def check_budget_plan() -> str:
    text = read("notes/token-budget-plan.md")
    rows = [r for r in re.findall(r"^\|(.+)\|$", text, re.M)
            if not r.strip().startswith(("Stage", "---"))]
    blank = [r.split("|")[0].strip() for r in rows if not r.split("|")[-1].strip()]
    empty = [h for h, body in sections(text).items() if not body]
    problems = []
    if len(rows) < 4:
        problems.append(f"table has {len(rows)}/4 stage rows")
    if blank:
        problems.append(f"{len(blank)}/4 estimates blank")
    if empty:
        problems.append(f"{len(empty)}/3 answers blank")
    assert not problems, "; ".join(problems)
    return f"{len(rows)} estimates, 3 answers"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


def check_budget_order() -> str:
    plan = git("log", "--format=%ct", "--", "notes/token-budget-plan.md").split()
    tickets = git("log", "--format=%ct %h %s", "--grep=^T0[0-9]:", "--extended-regexp").splitlines()
    tickets = [t for t in tickets if not t.split(" ", 2)[2].startswith("T00")]
    if not tickets:
        check_budget_plan()  # raises if the plan itself is unfinished
        dirty = git("status", "--porcelain", "--", "notes/token-budget-plan.md").strip()
        assert plan and not dirty, "commit the filled-in plan (no ticket commits yet, so still in time)"
        return "plan committed, no ticket commits yet"
    first_ticket = min(int(t.split()[0]) for t in tickets)
    assert plan and int(plan[0]) < first_ticket, "a T0N commit landed before the budget plan"
    return "plan committed before the first ticket commit"


CHUNKS = [
    ("field-notes", check_field_notes),
    ("client-brief", check_client_brief),
    ("budget-plan", check_budget_plan),
    ("budget-order", check_budget_order),
]


def main() -> int:
    failed = 0
    for name, check in CHUNKS:
        try:
            print(f"PASS  {name:<13} {check()}")
        except AssertionError as exc:
            failed += 1
            print(f"TODO  {name:<13} {exc}")
    print(f"\n{len(CHUNKS) - failed}/{len(CHUNKS)} chunks done")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
