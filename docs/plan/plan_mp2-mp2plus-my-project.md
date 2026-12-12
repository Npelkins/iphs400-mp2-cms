# Plan: MP2 (100 pts) and MP2plus (+30) for my project

Written 2026-12-10 from the two manuals, the two rubrics, the context-hook setup
guide and a survey of this repository. References: `M:` = MP2 manual, `R:` = MP2
rubric, `PM:` = MP2plus manual, `PR:` = MP2plus rubric (line numbers).

## 1. Target

| Part | Max | Target | How |
|---|---|---|---|
| MP2 Stage 1 | 15 | 15 | `mp2-mvp` tag with S1.1–S1.8 satisfied |
| MP2 Stage 2 | 85 | 84–85 | Factors A–H; H5 (1 pt, on-time) is already lost unless the instructor waives it |
| MP2plus | +30 (cap) | 30 | 36 points attempted: F2 via P1, F7, F5, S1; P3 as reserve |

## 2. Decisions needed before any work starts

These change what the plan runs on. Nothing else in the plan should start until
they are settled.

1. **Which repository.** This checkout is the private template
   `jon-chun/iphs400-mp2-cms-starter` (`isTemplate: true`). The manual requires a
   **public** copy named exactly `iphs400-mp2-cms`, created with "Use this
   template" (M:149-151); the Pages URL `https://{username}.github.io/iphs400-mp2-cms/`
   depends on that name. Recommendation: create that copy and execute everything
   there; keep this repository as the template. Copy `submission/` across.
2. **Deadlines have passed.** Stage 2 grace ended Oct 16 and MP2plus grace ended
   Oct 21, 2026. MP2 lateness costs H5 (1 pt) automatically and is otherwise the
   instructor's call (R:226). MP2plus lists a tag and email after the grace end
   as "no points" (PR:294-295) and routes lateness to the instructor (PR:401).
   If this is a reference or dry-run submission, treat dates as waived and say so
   in both reports.
3. **Commit authorship.** Every commit after base commit `eaea7b1…` must be
   authored by the student; any other author is deferred for review (R:14,
   R:366-372). Confirm the git identity in the new copy, and whether the
   `Co-Authored-By` trailer is acceptable to the grader.
4. **Path conflicts between `CLAUDE.md` and the rubrics.** The rubrics win for
   graded artifacts:
   - Handoffs: graded path is `docs/handoff/{NN}_{purpose}_{YYYYMMDD}.md` (R:40);
     `CLAUDE.md` uses `docs/handoffs/`. Write the `CLAUDE.md` one, then copy it to
     `docs/handoff/`.
   - Transcripts: graded path is
     `docs/transcripts/iphs400_mp2-cms_chat-session_{NN}_{first}-{last}_{YYYYMMDD}.md`
     (R:41, H2). Set `CMS_STUDENT` so the SessionEnd hook names them correctly.
5. **Ticket id vs issue number.** The spec issue is created first (B1), so T01 is
   not issue #1. Use `T0N:` for the ticket id and `Closes #<issue number>`.

## 3. What only the human can do

Unedited AI output in human-facing text is the largest single cost in the rubric
(factor A, 17 pts). Claude can draft, the human must write or rework these:

| Item | Rubric | What is needed |
|---|---|---|
| WordPress Playground tasks and field notes | S1.1, A2 | Do the six tasks; ≥5 observations in own words in `notes/cms-field-notes.md` |
| Client brief | A2 | `notes/client-brief.md`; real or plausible client, or Knox County plus ≥3 own details |
| Grill answers | A1 (5 pts) | ≥7 of 10 sampled answers add a client fact or override the recommendation with a reason |
| Report | A3, G1, B7c | ≥2 specifics only the author could write, ≤2 AI tells, real ledger numbers |
| README AI Use Statement | A4 | 2 real quoted prompts, 1 real model failure, models and skills, *Backends used* table |
| Own-words interjections | A5 | ≥3 commit messages, issue comments or review replies |
| MP2plus P3 "why" column, P4 runs | P3, P4 | Own words; P4 commands run in own terminal, not inside Claude |
| Accounts and UI steps | — | Template copy, `gh auth login`, `/setup-matt-pocock-skills`, Settings → Pages, both emails |

## 4. Starting state (this repository)

- **Exists:** T00 skeleton (`app/cli.py` with `serve`/`publish`/`deploy`,
  `app/main.py`, `app/publish.py`), context hooks and `settings.json` wiring,
  `scripts/check_submission.py`, ADR-001/002, fixed dependency stack.
- **Stubs:** `decide()` in `.claude/hooks/ctx_guard.py:67`, `spend()` in
  `scripts/usage_report.py:36`, `scripts/seed_demo.py:27`.
- **Missing:** the whole CMS (models, auth, CSRF, roles, posts, pages, users,
  sanitizer, real publish), every GitHub issue, both tags, `CONTEXT.md` terms,
  field notes, budget plan, `notes/setup_check.md`,
  `docs/process/compaction-log.md`, screenshots, report, README sections.
- **Not verified:** mattpocock skills installed at user level; `.venv`
  dependencies; live hook behaviour. Tests were not run (static reading: 15 pass,
  14 fail, all in the two exercise stubs).
- **Carry-over risks:** `dev/manual_setup_20260922.md` (instructor steps) and the
  top-level `transcripts/` exports are tracked and would come along in a template
  copy; `notes/usage-ledger.csv` already has 42 `unlabelled` rows.

## 5. MP2 execution, in order

One fresh session per stage and per ticket. Write the stage id into
`.claude/state/phase` first (`grill`, `spec`, `tickets`, `T01`…) so the ledger is
labelled (B7b).

### Phase 0 — Setup (human-led, ~30 min)
1. Create the public `iphs400-mp2-cms` copy; `uv sync`; `cp .env.example .env`;
   `uv run cms serve` shows "T00: hello admin".
2. `/setup-matt-pocock-skills` (tracker GitHub, default labels, single context);
   confirm with `/ask-matt`.
3. `claude --version >> notes/setup_check.md`. Commit
   `setup: template configured, T00 green`.
4. Read `scripts/check_submission.py` to learn the exact checks, including
   screenshot filenames, before producing any artifact.

### Phase 1 — Research and client (human-led, ~60 min)
- Playground tasks → `notes/cms-field-notes.md` (S1.1).
- `/clear`, `/research` on CMS vocabulary.
- `notes/client-brief.md` (five questions, M:282-290).

### Phase 2 — Exercises A and B (~45 min)
- **A (B6a):** `/clear`, `/tdd` to implement `decide()`; the 7 failing tests in
  `tests/test_ctx_guard.py` pass; do not edit the tests. Follow the setup guide
  steps 8–10; commit `setup: context-threshold warning hook`. Trigger one
  compaction so `docs/process/compaction-log.md` exists.
- **B (B7a):** write `notes/token-budget-plan.md` (stage/model/effort table from
  what `/model` offers, plus the three written answers) and commit it **before
  the first `/implement` commit**. `/clear`, `/tdd` to implement `spend()`.

### Phase 3 — Grill, spec, tickets (one unbroken window, ~60–90 min)
1. `/clear`, `/grill-with-docs` with the prompt at M:432. The human answers
   (A1). Stop when posts, pages, permissions, publishing and out-of-scope are
   settled. `CONTEXT.md` reaches ≥8 client-domain terms (S1.2).
2. `/to-spec` → one `spec` issue: problem, users, the 7 capabilities in own
   words, out-of-scope list (S1.4). Created before every ticket (B1).
3. `/to-tickets` → 7–9 `ticket` issues, each with acceptance criteria and a
   `Blocked by` line (S1.5, B2), each a vertical slice.

Ticket set as published on 2026-12-11 (spec #1, tickets #2–#9). The grill
merged Related pages into the Pages ticket, so there are eight, not nine:

| Ticket | Issue | Slice | Capability | Blocked by |
|---|---|---|---|---|
| T01 | #2 | Sign in/out: users, argon2, CSRF, per-test database, seeded Admin and Editor | 1, 2 | none |
| T02 | #3 | Draft Posts: slug rules, shared Markdown renderer (nh3), preview, fidelity test | 3, 5, 7 | #2 |
| T03 | #4 | Publish/Unpublish, slug lock, Editor limits, Posts export | 2, 3, 7 | #3 |
| T04 | #5 | Pages, flat nav, home page, Related pages | 4, 7 | #4 |
| T05 | #6 | Corrections on anything ever Published (ADR-003) | 3, 4 | #5 |
| T06 | #7 | Dashboard counts, awaiting-review list, filterable content list | 5 | #5 |
| T07 | #8 | User management: create, deactivate, Admin handover | 2, 6 | #2 |
| T08 | #9 | Seed the real TSLL content, end-to-end export test, deploy | 7 | #6, #7, #8 |

Working order: T01 → T02 → T03 (then Phase 5) → T07 → T04 → T05/T06 → T08.
T07 needs only T01, so it can move earlier if a session is short.

Every ticket touches model, route, template and test (B3: ≥3 of 4).

### Phase 4 — Ticket loop (T01–T08)
Per ticket, in blocking order:
1. `echo T0N > .claude/state/phase`; `/clear`; `/implement #N` (drives `/tdd`).
   The transcript must open with `/clear` then `/implement` (B6b).
2. Name tests after the acceptance criteria they cover (E2).
3. `/code-review`; fix or reject each finding with a reason (rejections in own
   words count for A5).
4. Post findings and resolutions as an issue comment **before** closing (B5).
5. Commit `T0N: … Closes #N`, push; `gh issue view N` shows CLOSED with the
   comment above the close.
6. Context: at 50% finish the cycle, at 60% `/compact keep: …`, at 80%
   `/handoff` and copy to `docs/handoff/`. At most one `auto` compaction overall.
7. After T01: `uv run python scripts/usage_report.py --remaining 7`; after T03:
   `--remaining 5`.
8. Record one real drift instance (ticket, quoted code or claim, what caught it)
   for the report (G1b).

Constraints that hold throughout: relative paths only; CSRF on every
state-changing form; no file over 500 lines; no commented-out code; no literal
`PASSWORD=`, `SECRET`, `api_key` or `sk-` strings in new commits beyond what the
template already has (D5 grep, R:414); ask before any dependency.

### Phase 5 — Stage 1 checkpoint (after T03, #4)
`uv run cms publish` and `uv run cms deploy`; Settings → Pages → `gh-pages`
root; `git grep -n 'href="/\|src="/' gh-pages -- '*.html'` returns nothing;
`check_submission.py --stage 1` reports 0 failures; `git tag mp2-mvp` and push
(S1.6–S1.8, H3).

### Phase 6 — Hardening and evidence (after T08, #9)
- Clean-clone rehearsal of the judge's path: `uv sync`, `cp .env.example .env`,
  `seed_demo.py`, `cms serve --port 8000`, `pytest` (C1–C7, E1, E4).
- D2: replay one POST per form without the token. D3: editor and anonymous tests
  cover every admin-only route. D4: both XSS payloads inert in preview and export.
- F2–F4: crawl the published site for broken links; check 390 px overflow on the
  home page and three admin screens; flash message after each save.
- 12 screenshots in `docs/screenshots/`: login, dashboard, content list, editor,
  users, editor-denied at 1280 and 390 px (G3).
- README: Live URL, Run locally, AI Use Statement with *Backends used* (G2, A4).
- Report `docs/iphs400_mp2-web-cms_report_{first}-{last}_{YYYYMMDD}.md`, 1–2
  pages, four questions plus plan-vs-actual from the ledger (G1, A3, B7c).

### Phase 7 — Submit MP2
`check_submission.py --stage 2` reports 0 failures (H1); `git tag mp2-final`,
push tags; email `IPHS400 MP2 Stage 2 — First Last` with repo URL, Pages URL,
tag, report attached (H4).

### Rubric coverage

| Factor | Pts | Earned in |
|---|---|---|
| Stage 1 | 15 | Phases 1–5 |
| A Authenticity | 17 | Section 3 items; Phases 1, 3, 4, 6 |
| B Workflow | 17 | Phases 2–4 (ordering and timestamps cannot be repaired afterwards) |
| C Functionality | 15 | T01–T08, Phase 6 rehearsal |
| D Security | 8 | T01, T02, T03, T07, Phase 6 |
| E Tests and code | 8 | Every ticket, Phase 6 |
| F Site and UX | 7 | T04, T06, T08, Phase 6 |
| G Report and docs | 6 | Phase 6 |
| H Compliance | 7 | Phases 5–7 (H5 at risk: late) |

## 6. MP2plus execution (after `mp2-final`)

Gate: if any check or test that passed at `mp2plus-base` fails at
`mp2plus-final`, every exercise scores 0 (PR:68-69). Existing test files may
only gain lines. Run both checks after every exercise.

### Part 0 (required, 0 pts)
Run the checker and pytest; `git tag mp2plus-base mp2-final` and push; write
`notes/mp2plus-plan.md` (exercises, minute estimates, last lines of both
checks); commit `mp2plus: plan`.

### Chosen set — 36 points against a cap of 30

| Order | Exercise | Pts | Why |
|---|---|---|---|
| 1 | F2 Categories and tags, built through P1 pull request | 8 + 6 | Each function step is a full point; P1 adds only PR overhead |
| 2 | F7 Plugin system with reading-time plugin | 9 | 6 points over 6 steps, no rounding loss |
| 3 | F5 Site search | 7 | No schema change, no admin routes, low gate risk |
| 4 | S1 Access matrix, last | 6 | Test-only; covers F7's `/admin/settings` |
| Reserve | P3 Decision record | 6 | Needs own-words "why"; F5's single-script exception is a ready ADR-003 |

Avoided: S2 and F9 (may force changes to MP2 login or config assertions), F8
(can break `test_t00.py`), F1/F3/F4/F6 (rounding loses a point on one missed step).

### Per-feature runbook (PM:119-131)
1. `gh issue create --label stretch --title "MP2plus Fn: …"`, body = the
   acceptance table word for word, last line `Blocked by: none`. The issue must
   exist before the first push.
2. `echo T<issue#> > .claude/state/phase`; `/clear`; the manual's feature prompt.
3. Tests in `tests/test_{slug}.py` named `test_step<k>_…` (F2's file is
   `tests/test_taxonomy.py`).
4. `/code-review`; findings comment before close; commit `T<n>: … Closes #<n>`.
5. Screenshots `docs/screenshots/mp2plus-{slug}-1280.png` and `-390.png`.
6. Schema change → `rm cms.db && uv run python scripts/seed_demo.py`.

### Exercise-specific points
- **F2 + P1:** `git switch -c mp2plus-categories` from `main`; `gh pr create
  --body "Closes #<n>"`; post findings on the PR, then push **at least one commit
  after that comment**, then `gh pr merge --merge --delete-branch`. If the review
  finds nothing, strengthen the weakest test as the fix commit. Add the new
  terms to `CONTEXT.md`; post-page links need `../`.
- **F7:** registry with `before_publish` and `render_body`; discovery from
  `app/plugins/` in file-name order; admin-only `/admin/settings` backed by a
  `settings` table.
- **F5:** `site/search-index.json` from published items only; one plain script
  of ≤60 lines; relative fetch; home page links to `search.html`.
- **S1:** `tests/test_access_matrix.py` collects admin-only routes from
  `create_app().routes` via the admin-only dependency — never a typed list.

### Submit MP2plus
Report `docs/iphs400_mp2plus-web-cms_report_{first}-{last}_{YYYYMMDD}.md` with
one row per exercise copied from its "Report row" (only rows are scored) and at
most one sentence each on what is broken; commit before the tag. Run both
checks; `git tag mp2plus-final` and push; email `IPHS400 MP2plus - First Last`
with repo URL, Pages URL, tag, report attached.

## 7. Model delegation

Fable orchestrates and keeps the judgement calls; smaller models take bounded
work. The manual requires Anthropic models for grill, spec, tickets and
`/code-review` (M:625-666).

| Work | Model | Parallel? |
|---|---|---|
| Grill, spec, tickets, drift decisions, final review of each ticket | Fable (main session) | No — one unbroken window |
| `/implement` per ticket | Opus | No — tickets run in blocking order, one fresh session each (B6b) |
| `/code-review` | Opus, fresh subagent | Per ticket |
| Phase 6 audits: CSRF replay, access-route coverage, link crawl, 390 px overflow, D5 history grep, file-length check | Haiku | Yes — all independent, read-only |
| Screenshots, checker runs, clean-clone rehearsal | Haiku | Yes |
| MP2plus F5 and F7 after F2 merges | Opus | Only in separate worktrees, and only if they touch disjoint files; otherwise serial, because every exercise must leave both checks green |

Parallelism is deliberately limited to audits and evidence: the workflow points
(B4, B5, B6) depend on per-ticket ordering that GitHub timestamps record.

## 8. Open ambiguities to confirm with the instructor or the checker

- Whether the 15 Stage 1 points come from the tag alone or from S1.1–S1.8 (R:11, R:28).
- Screenshot filename pattern for the 12 MP2 screenshots (R:45) — read the checker.
- H4 "three links" when the third item is a tag name (R:27, R:222).
- Starting `{NN}` for `docs/handoff/` (empty today; assume 01).
- Whether the template's tracked `transcripts/` and `dev/` files should exist in
  the student copy.
