#!/usr/bin/env bash
# Phase 4 (the ticket loop): one ticket per fresh Claude session, in blocking order.
#
#   scripts/phase4.sh status        every ticket: state, open blockers, review comment
#   scripts/phase4.sh next          the next ticket you can start
#   scripts/phase4.sh start [T0N]   pre-flight checks, set the phase, launch a fresh
#                                   session whose first message is /implement #N
#                                   (default: the next startable ticket)
#   scripts/phase4.sh finish T0N    after /exit: check the issue closed correctly,
#                                   the review came first, the commit is pushed,
#                                   tests pass; list what is left to commit
#
# Model and effort follow notes/token-budget-plan.md (Sonnet 5.5, medium).
# Override for one run:  MODEL=opus EFFORT=high scripts/phase4.sh start T03
# Pre-flight only, no launch and no phase change:  DRY_RUN=1 scripts/phase4.sh start
set -euo pipefail
cd "$(dirname "$0")/.."

MODEL="${MODEL:-sonnet}"
EFFORT="${EFFORT:-medium}"
ORDER="T01 T02 T03 T07 T04 T05 T06 T08"   # plan Phase 4 working order

ok()   { printf '  ok    %s\n' "$1"; }
warn() { printf '  WARN  %s\n' "$1"; }
fail() { printf '  FAIL  %s\n' "$1"; FAILED=1; }

# Issue number for a ticket id, read from the "T0N — ..." issue title.
issue_of() {
  gh issue list --state all --label ticket --limit 50 --json number,title \
    --jq ".[] | select(.title | startswith(\"$1 \")) | .number" | head -1
}
state_of()     { gh issue view "$1" --json state --jq .state; }
blockers_of()  { gh api "repos/{owner}/{repo}/issues/$1" --jq '.issue_dependencies_summary.blocked_by // 0'; }
# 1 if a comment mentioning the code review exists (dated before closedAt when closed).
reviewed() {
  gh issue view "$1" --json comments,closedAt --jq '
    .closedAt as $c
    | [.comments[]
       | select(.body | test("code[- ]review"; "i"))
       | select($c == null or .createdAt < $c)]
    | if length > 0 then 1 else 0 end'
}

status() {
  printf '  %-4s %-4s %-7s %-9s %s\n' "id" "#" "state" "blockers" "review"
  for t in $ORDER; do
    n=$(issue_of "$t")
    if [ -z "$n" ]; then printf '  %-4s (no issue found)\n' "$t"; continue; fi
    r=$(reviewed "$n"); [ "$r" = 1 ] && r=yes || r=-
    printf '  %-4s %-4s %-7s %-9s %s\n' "$t" "#$n" "$(state_of "$n")" "$(blockers_of "$n") open" "$r"
  done
}

next_ticket() {
  for t in $ORDER; do
    n=$(issue_of "$t"); [ -n "$n" ] || continue
    [ "$(state_of "$n")" = OPEN ] || continue
    [ "$(blockers_of "$n")" = 0 ] || continue
    echo "$t"; return 0
  done
  return 1
}

start() {
  t="${1:-}"
  if [ -z "$t" ]; then
    t=$(next_ticket) || { echo "No open ticket is unblocked. Run: scripts/phase4.sh status"; exit 1; }
  fi
  n=$(issue_of "$t")
  [ -n "$n" ] || { echo "No ticket issue titled '$t — ...'"; exit 1; }

  FAILED=0
  echo "Pre-flight for $t (#$n)"
  if gh auth status >/dev/null 2>&1; then ok "gh logged in"; else fail "gh is not logged in"; fi
  [ "$(git branch --show-current)" = main ] && ok "on main" || warn "not on main"
  if [ "$(state_of "$n")" = OPEN ]; then ok "#$n is open"; else fail "#$n is already closed"; fi
  b=$(blockers_of "$n")
  if [ "$b" = 0 ]; then ok "no open blockers"; else fail "#$n still has $b open blocker(s)"; fi
  dirty=$(git status --porcelain --untracked-files=no | grep -v 'notes/usage-ledger.csv' || true)
  if [ -z "$dirty" ]; then ok "working tree clean"; else fail "uncommitted changes to tracked files; commit or stash first:"; echo "$dirty" | sed 's/^/          /'; fi
  stray=$(git status --porcelain -- docs/transcripts | grep '^??' || true)
  if [ -z "$stray" ]; then ok "no stray transcripts"; else warn "uncommitted transcript(s) from the last session: commit them"; fi
  if git log -1 --format=%h -- notes/token-budget-plan.md | grep -q .; then ok "token budget plan committed (B7a)"; else fail "commit notes/token-budget-plan.md before the first /implement commit"; fi
  if uv run pytest -q >/dev/null 2>&1; then ok "test suite green before starting"; else fail "test suite is red; fix it before starting a new ticket"; fi
  if [ "$FAILED" = 1 ]; then echo; echo "Fix the FAIL lines, then re-run."; exit 1; fi

  if [ -n "${DRY_RUN:-}" ]; then echo; echo "DRY_RUN: would set phase to $t and launch /implement #$n"; exit 0; fi
  echo "$t" > .claude/state/phase
  ok "phase set to $t"
  cat <<EOF

Launching a fresh Claude session ($MODEL, effort $EFFORT) with: /implement #$n
In the session:
  1. Let it drive /tdd and /code-review. Where you disagree with a finding,
     reply in your own words with the reason (rubric A5).
  2. Then type:
     Post the code-review findings and how each was resolved as a comment on
     issue #$n, then commit and push with a message that starts "$t:" and ends
     "Closes #$n".
  3. /exit, then run:  scripts/phase4.sh finish $t

EOF
  exec claude --model "$MODEL" --effort "$EFFORT" "/implement #$n"
}

finish() {
  t="${1:-$(cat .claude/state/phase 2>/dev/null || true)}"
  case "$t" in T0[1-8]) ;; *) echo "Usage: scripts/phase4.sh finish T0N"; exit 2 ;; esac
  n=$(issue_of "$t")
  FAILED=0
  echo "Checks for $t (#$n)"
  if [ "$(state_of "$n")" = CLOSED ]; then ok "#$n is closed"; else fail "#$n is still open"; fi
  if [ "$(reviewed "$n")" = 1 ]; then ok "code-review comment posted before close (B5)"; else fail "no code-review comment dated before the close (B5)"; fi
  c=$(git log --format='%H%x09%s' --grep="Closes #$n($|[^0-9])" -E | awk -F'\t' -v t="$t:" 'index($2, t) == 1 {print $1; exit}')
  if [ -n "$c" ]; then ok "commit ${c:0:7} starts '$t:' and closes #$n"; else fail "no commit starting '$t:' with 'Closes #$n'"; fi
  if [ -n "$c" ] && git fetch -q origin && git merge-base --is-ancestor "$c" origin/main; then ok "pushed to origin/main"; else fail "closing commit is not on origin/main"; fi
  if uv run pytest -q >/dev/null 2>&1; then ok "test suite green"; else fail "test suite is red"; fi

  echo
  echo "Left to commit:"
  git status --short -- docs/transcripts docs/handoff docs/handoffs notes/usage-ledger.csv docs/process
  echo
  echo "Reminders:"
  case "$t" in
    T01) echo "  - uv run python scripts/usage_report.py --remaining 7" ;;
    T03) echo "  - uv run python scripts/usage_report.py --remaining 5"
         echo "  - Phase 5 (Stage 1 checkpoint): cms publish, cms deploy, check_submission.py --stage 1, tag mp2-mvp" ;;
    T08) echo "  - Phase 4 is done: Phase 6 (hardening and evidence) is next" ;;
  esac
  echo "  - Note any drift you caught in this ticket for the report (G1b)"
  echo "  - A handoff, if you wrote one, also goes in docs/handoff/ (graded path)"
  if [ "$FAILED" = 0 ] && nt=$(next_ticket); then echo; echo "Next: scripts/phase4.sh start $nt"; fi
  [ "$FAILED" = 0 ] || exit 1
}

case "${1:-}" in
  status) status ;;
  next) next_ticket || { echo "No open ticket is unblocked."; exit 1; } ;;
  start) start "${2:-}" ;;
  finish) finish "${2:-}" ;;
  *) sed -n '2,16p' "$0"; exit 2 ;;
esac
