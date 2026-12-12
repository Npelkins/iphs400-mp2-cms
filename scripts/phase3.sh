#!/usr/bin/env bash
# Phase 3 (grill -> spec -> tickets) in one command per end of the session.
#
#   scripts/phase3.sh start    pre-flight checks, set phase=grill, launch Claude on
#                              Opus/high with the /grill-with-docs kickoff prompt
#   scripts/phase3.sh finish   after /exit: run the checks and list what to commit
#
# Inside the session, between stages, type:
#   ! echo spec > .claude/state/phase      then  /to-spec
#   ! echo tickets > .claude/state/phase   then  /to-tickets
#   ! python3 scripts/pipeline_check.py --decisions   (spec vs your grill-prep answers)
set -euo pipefail
cd "$(dirname "$0")/.."

KICKOFF='/grill-with-docs I am building a small CMS for a site presenting my TSLL 2026 research on how LLMs read ambiguous early modern Spanish scenes in Don Quixote, run by me with an assistant who drafts. Here are my field notes: notes/cms-field-notes.md and my brief: notes/client-brief.md. The 7 required capabilities are in the manual; help me decide what they mean for this client.'

ok()   { printf '  ok    %s\n' "$1"; }
warn() { printf '  WARN  %s\n' "$1"; }
fail() { printf '  FAIL  %s\n' "$1"; FAILED=1; }

start() {
  FAILED=0
  echo "Pre-flight"
  if python3 scripts/notes_check.py >/dev/null; then ok "notes_check 4/4"; else fail "notes_check is not 4/4 (run: python3 scripts/notes_check.py)"; fi
  if grep -qE '^ *>[[:space:]]*$' notes/grill-prep.md; then fail "notes/grill-prep.md has blank answers"; else ok "grill-prep answered"; fi
  untracked=$(git status --porcelain -- docs/transcripts | grep '^??' || true)
  if [ -n "$untracked" ]; then warn "uncommitted transcript(s) from the last session: commit them first"; else ok "no stray transcripts"; fi
  if ! gh auth status >/dev/null 2>&1; then fail "gh is not logged in (/to-spec and /to-tickets need it)"; else ok "gh logged in"; fi
  n=$(gh issue list --state all --label spec --json number --jq length 2>/dev/null || echo 0)
  t=$(gh issue list --state all --label ticket --json number --jq length 2>/dev/null || echo 0)
  if [ "$n" != 0 ] || [ "$t" != 0 ]; then warn "$n spec / $t ticket issues already exist (B1 needs the spec created first)"; else ok "no spec or ticket issues yet"; fi
  if [ "$FAILED" = 1 ]; then echo; echo "Fix the FAIL lines, then re-run."; exit 1; fi

  echo grill > .claude/state/phase
  ok "phase set to grill"
  echo
  echo "Launching Claude (Opus, effort high) with the grill kickoff prompt."
  echo "Answer in your own words; override the recommendation at least twice, with a reason."
  echo
  exec claude --model opus --effort high "$KICKOFF"
}

finish() {
  echo "Checks"
  python3 scripts/pipeline_check.py --decisions || true
  echo
  echo "Uncommitted Phase 3 files:"
  git status --short -- docs/transcripts CONTEXT.md docs/adr notes/usage-ledger.csv
  echo
  echo "Ask Claude to commit these, or run:"
  echo "  git add docs/transcripts CONTEXT.md docs/adr notes/usage-ledger.csv && git commit -m 'grill: CONTEXT.md, spec and tickets'"
}

case "${1:-}" in
  start) start ;;
  finish) finish ;;
  *) sed -n '2,12p' "$0"; exit 2 ;;
esac
