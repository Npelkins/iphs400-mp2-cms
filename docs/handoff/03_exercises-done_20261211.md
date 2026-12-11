# Handoff 03: Exercises A and B done, next is the human chunk (2026-12-11)

Read this first in any new session. It supersedes the status table in handoff 02.

## Done
- `ca4078b` Exercise A: `decide()` in `.claude/hooks/ctx_guard.py`. Warns once per
  upward band crossing; always stores the current band so a drop after `/compact`
  re-arms the warning.
- `0d5aa26` Exercise B: `spend()` in `scripts/usage_report.py`. Sums the rises
  between consecutive non-blank readings; a drop (window reset) counts as zero.
- Full suite: `uv run --with pytest pytest -q` → 29 passed.
- Setup guide steps 6–8 run and pass (settings valid; status line, warning, then silence).
- `check_submission.py --stage 2`: 15/22. Remaining fails are later phases, plus
  `docs/process/compaction-log.md`.
- `notes/setup_check.md` was already complete in `55146b1` (handoff 02 was wrong to list it as missing).
- mattpocock skills are installed at user level (`~/.claude/skills`), so handoff 02's blocker 1 is cleared.

## Gotchas found
1. **Start Claude from the repo root** (`cd ~/code/iphs400-mp2-cms && claude`). The
   2026-12-11 session ran from `~/code`, so project hooks never fired: no ledger rows,
   no saved transcript. A session started anywhere else breaks B7b (ledger covers
   ≥90% of transcripts) and the transcript record.
2. Running the guide's step 8 by hand appends `demo` rows to `notes/usage-ledger.csv`
   through `log_usage()`. Drop them afterwards with `git checkout -- notes/usage-ledger.csv`.
3. `notes/cmdlog.txt` and the root `2026-11-14-172515-…txt` export are listed in
   `.git/info/exclude`. Never commit them (they hold machine paths).

## Next, in order
1. **Setup guide step 9 (human, 5 min).** In the repo root:
   `CTX_WARN_PCT=1 CTX_COMPACT_PCT=2 claude` → `/hooks` → `say hi` →
   `/compact keep: hook test` → check the row in `docs/process/compaction-log.md` →
   delete that test row, keeping the file → `/exit`. Then commit
   `setup: context-threshold warning hook` (B6a).
2. **Human-written notes, graded under factor A:** `notes/cms-field-notes.md`
   (WordPress Playground, 6 tasks, ≥5 observations), `notes/client-brief.md` (5 questions),
   `notes/token-budget-plan.md` (table edited to match `/model`, plus 3 written answers).
   The budget plan must be committed **before the first `/implement` commit** (B7a).
3. `/clear` then `/research how content management systems model content, users and roles, and publishing — compare WordPress, Drupal, and static-site generators`
4. `echo grill > .claude/state/phase`, `/clear`, `/grill-with-docs` (prompt in manual 6.1),
   then `/to-spec`, then `/to-tickets` in the same window.
5. Ticket loop, one fresh session per ticket (plan section 5, Phase 4).
