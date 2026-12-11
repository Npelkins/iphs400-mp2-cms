# Handoff 02 — plan integrated, repo state after machine move (2026-12-11)

Read this first in any new session. It supersedes the status table in
`01_gate-plan_20261114.md`; that file still holds the original gate list.

## What changed today
- The repo moved from `~/code/imported/iphs400-mp2-cms` to `~/code/iphs400-mp2-cms`.
  `.venv` rebuilt with `uv sync`. Remote `Npelkins/iphs400-mp2-cms`, `main` in sync.
- Imported the points plan from `~/code/iphs400-mp2-cms-starter_ref/submission/`
  into `docs/plan/`:
  - `docs/plan/plan_mp2-mp2plus-my-project.md` — full MP2 + MP2plus plan (written 2026-12-10).
  - `docs/plan/prompt_mp2.md` — the prompt that produced it.
  The plan was written against the template checkout, so its section 2 item 1
  ("which repository") is already settled: work happens here, in `iphs400-mp2-cms`.
- Nothing else from the reference repo was copied. Its manuals, rubrics, setup
  guide, ADRs and code are identical to what is already here.

## Where things stand (plan phase → status)
| Plan phase | Status |
|---|---|
| 0 Setup | Repo, `uv sync`, `.env` with `CMS_STUDENT=nic-pechon-elkins`, T00 green (`/admin` → "T00: hello admin"). **Missing:** mattpocock skills on this machine, `notes/setup_check.md`. |
| 1 Research and client | Not started. `notes/cms-field-notes.md`, `CONTEXT.md`, `notes/token-budget-plan.md` are still template text. |
| 2 Exercises A and B | In progress: phase file says `exA`. Tests: 15 passed, 14 failed (all in `tests/test_ctx_guard.py`, `tests/test_usage_report.py`). No `docs/process/compaction-log.md`. |
| 3–7 | Not started. No GitHub issues, no tags, Pages not enabled. |

`check_submission.py --stage 2`: 14/22 pass (presence checks only).

## Blockers, in order
1. **Skills not installed on this machine** (needed for `/tdd`, `/grill-with-docs`,
   `/to-spec`, `/to-tickets`, `/implement`, `/handoff`). Per `.claude/skills/PINNED.md`,
   the student runs in the repo:
   `npx skills@latest add mattpocock/skills`, then in Claude Code
   `/setup-matt-pocock-skills` (tracker GitHub, default labels, single context), then
   `claude --version >> notes/setup_check.md; ls .claude/skills >> notes/setup_check.md`.
2. **`CLAUDE.md` long-sessions block** is the instructor's environment standard. It
   says exports from other machines are "the owner's work" and puts handoffs in
   `docs/handoffs/`; the rubric grades `docs/handoff/` and `docs/transcripts/`.
   Rubric wins for graded artifacts (plan section 2 item 4). Do not follow its
   "foreign files are the owner's work" rule for transcripts or the ledger.
3. Never commit `notes/cmdlog.txt` or the stray root file
   `2026-11-14-172515-local-command-caveat…txt` (local, machine paths).

## Done 2026-12-11: instructor records removed, transcripts renumbered
- Commit `ee09deb` removed records that came from the instructor's reference repo
  (`jon-chun`, `/Users/jonc`), not from the student's sessions: two transcripts that
  had been renamed to the student's name in `0acadeb`, root `transcripts/` (4 files),
  `docs/handoffs/2026-10-29_0330_security-scan-remediation-claude.md`, and ledger
  rows for sessions c73d83ab, 8ee601d3, b1d69112, 5bd9284a, ee36bf94.
- The student's transcripts are now numbered 01–06 in session order and match the
  ledger one to one: 01 3299b0e7, 02 4a6d90f3, 03 893383de, 04 88d33dd6,
  05 c03e54cf, 06 35bec15f. A duplicate export of 88d33dd6 was dropped. The hook
  numbers the next export 07. Older transcripts may mention pre-renumbering file
  names in their text; they are left unedited.
- `git config core.fileMode false` is set locally (the move had flipped file modes).

## Rules that protect the grade (unchanged from handoff 01)
The student writes all human-facing text (field notes, client brief, grill answers,
report, README AI statement). Claude gives prompts and checklists only. One ticket per
fresh session; write the phase to `.claude/state/phase` first. Keep a drift note.
`notes/token-budget-plan.md` must be committed before the first `/implement` commit.

## Next prompts (after blocker 1 is cleared)
```text
/clear
/tdd Implement decide() in .claude/hooks/ctx_guard.py so the failing tests in tests/test_ctx_guard.py pass. Do not change the tests.
```
```text
/clear
/tdd Implement spend() in scripts/usage_report.py so tests/test_usage_report.py passes. Do not change the tests.
```
Then follow `docs/plan/plan_mp2-mp2plus-my-project.md` from Phase 1 (field notes,
client brief), Phase 2B (budget plan), Phase 3 (grill → spec → tickets).
