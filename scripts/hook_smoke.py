#!/usr/bin/env python3
"""Scripted version of the "Step 1: live hook test" (MP2 Exercise A).

    python3 scripts/hook_smoke.py          # run every chunk
    python3 scripts/hook_smoke.py -v       # also print each hook's output

Runs the same chain a live session does, in this order:
  1. settings      .claude/settings.json wires statusLine, Stop, PreCompact, SessionEnd
  2. statusline    a fake session JSON prints "[<model>] ctx N% ▓░…" and writes ctx state
  3. stop          with CTX_WARN_PCT=1 the Stop hook prints "Context N%: …" once,
                   stays quiet on the next turn, and adds a usage-ledger row for each turn
  4. precompact    a manual "/compact keep: hook test" writes the row
                   "| manual | keep: hook test |" to the compaction log

Every hook runs against a throwaway copy of .claude/ in a temp directory
(CLAUDE_PROJECT_DIR points there), so the real phase file, usage ledger and
compaction log are never touched and nothing needs cleaning up afterwards.

This covers the hooks themselves. It cannot prove that Claude Code loaded
them: run /hooks in a real session once for that.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / ".claude" / "hooks"
SESSION = "smoke000-0000-0000-0000-000000000000"
VERBOSE = False


def run_hook(name: str, event: dict, project: Path, **env: str) -> str:
    full_env = {**os.environ, "CLAUDE_PROJECT_DIR": str(project), **env}
    full_env.pop("ANTHROPIC_BASE_URL", None)  # keep the status-line tag predictable
    proc = subprocess.run(
        [sys.executable, str(HOOKS / name)],
        input=json.dumps(event), capture_output=True, text=True,
        env=full_env, timeout=10,
    )
    if proc.returncode != 0:
        raise AssertionError(f"{name} exited {proc.returncode}: {proc.stderr.strip()}")
    if VERBOSE and proc.stdout.strip():
        print(f"      {name} -> {proc.stdout.strip()}")
    return proc.stdout


def check_settings(_: Path) -> str:
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    hooks = settings.get("hooks", {})
    wanted = {
        "Stop": "ctx_guard.py",
        "PreCompact": "ctx_compact_log.py",
        "SessionEnd": "save_transcript.py",
    }
    for event, script in wanted.items():
        commands = [h.get("command", "") for m in hooks.get(event, []) for h in m.get("hooks", [])]
        assert any(script in c for c in commands), f"{event} does not run {script}"
        assert (HOOKS / script).exists(), f"{script} is missing"
    status = settings.get("statusLine", {}).get("command", "")
    assert "ctx_statusline.py" in status, "statusLine does not run ctx_statusline.py"
    return "statusLine, Stop, PreCompact and SessionEnd are wired"


def check_statusline(project: Path) -> str:
    event = {
        "session_id": SESSION,
        "model": {"display_name": "Smoke"},
        "context_window": {"used_percentage": 12.0},
        "workspace": {"project_dir": str(project)},
    }
    line = run_hook("ctx_statusline.py", event, project).strip()
    assert re.match(r"^\[Smoke\] ctx 12% [▓░]{10}", line), f"unexpected status line: {line!r}"
    state = project / ".claude" / "state" / f"ctx_{SESSION}.json"
    assert state.exists(), "status line did not write ctx state"
    return line


def check_stop(project: Path) -> str:
    event = {"session_id": SESSION, "hook_event_name": "Stop", "cwd": str(project)}
    env = {"CTX_WARN_PCT": "1", "CTX_COMPACT_PCT": "2"}
    ledger = project / "notes" / "usage-ledger.csv"

    first = run_hook("ctx_guard.py", event, project, **env).strip()
    assert first, "Stop hook printed nothing on the first crossing"
    msg = json.loads(first).get("systemMessage", "")
    assert msg.startswith("Context 12%:"), f"unexpected message: {msg!r}"

    second = run_hook("ctx_guard.py", event, project, **env).strip()
    assert not second, f"Stop hook warned twice for the same band: {second!r}"

    rows = ledger.read_text().splitlines()
    assert len(rows) == 3, f"expected header + 2 ledger rows, got {len(rows)} lines"
    assert ",setup," in rows[1], f"ledger row lacks phase 'setup': {rows[1]!r}"
    return msg


def check_precompact(project: Path) -> str:
    event = {
        "session_id": SESSION, "hook_event_name": "PreCompact",
        "trigger": "manual", "custom_instructions": "keep: hook test",
        "cwd": str(project),
    }
    run_hook("ctx_compact_log.py", event, project)
    log = (project / "docs" / "process" / "compaction-log.md").read_text().splitlines()
    assert log[2] == "| UTC time | Session | Trigger | Focus note |", "log header is wrong"
    assert log[-1].endswith("| manual | keep: hook test |"), f"unexpected row: {log[-1]!r}"
    return log[-1]


CHUNKS = [
    ("settings", check_settings),
    ("statusline", check_statusline),
    ("stop", check_stop),
    ("precompact", check_precompact),
]


def main() -> int:
    global VERBOSE
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("-v", "--verbose", action="store_true")
    VERBOSE = parser.parse_args().verbose

    failed = 0
    with tempfile.TemporaryDirectory(prefix="hook-smoke-") as tmp:
        project = Path(tmp)
        shutil.copytree(ROOT / ".claude" / "hooks", project / ".claude" / "hooks",
                        ignore=shutil.ignore_patterns("__pycache__"))
        (project / ".claude" / "state").mkdir()
        (project / ".claude" / "state" / "phase").write_text("setup\n")
        for name, check in CHUNKS:
            try:
                print(f"PASS  {name:<11} {check(project)}")
            except Exception as exc:  # report every chunk, not just the first failure
                failed += 1
                print(f"FAIL  {name:<11} {exc}")
    print(f"\n{len(CHUNKS) - failed}/{len(CHUNKS)} chunks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
