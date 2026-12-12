# Report raw material (facts only, not the report)

The report is yours to write: `docs/iphs400_mp2-web-cms_report_nicholas-pechon-elkins_20261211.md`
(check the name pattern in the manual; 1-2 pages; four questions). This file is a fact sheet with
sources. Nothing here is phrased for you to paste. The rubric (A3, G1, B7c) wants at least two
specifics only you could write and at most two AI tells, so use your own words and your own memory
of what each moment felt like. Items marked **YOURS** are things only you can supply.

## Q1. What was built, and which grill decisions were yours?

Built (all committed, pushed, deployed; 166 tests pass; about 1,500 lines of app code, 1,800 of tests):
- Local admin console: FastAPI + Jinja + SQLite. Sign in/out, Posts and Pages, preview, Publish and
  Unpublish, Corrections, dashboard and filterable list, user management with Admin handover.
- `cms publish` renders only Published content to `site/` (relative links); `cms deploy` pushes `gh-pages`.
- Live: https://npelkins.github.io/iphs400-mp2-cms/ (8 tickets, issues #2-#9, all closed; spec #1 still open).

Your decisions, with where to find the wording (grill = session 10 transcript,
`docs/transcripts/..._session_10_...`; also `CONTEXT.md`, `docs/adr/ADR-003-corrections-not-revisions.md`):
- You asked for your own handwritten prep answers to be used instead of the AI recommendations, "to be
  sure to get a higher grade for human input" (session 10, 00:25). The assistant then asked each question
  with AskUserQuestion showing its recommendation, your prior answer and a free-text box.
- Round 3 found four of your answers collided with earlier decisions; you resolved them.
- ADR-003: any change to ever-Published content needs a dated public Correction; no revision history.
  The three alternatives you rejected are written in the ADR.
- Spec choices: five spec choices asked one by one (session 10, 00:41). Q6 "any save" rule: every save of
  ever-Published content needs a Correction, including nav order and Related page.
- Translation keeps two senses in the glossary (you chose that, session 10, 00:37).
- Home flag: only a Published Page can displace the home (T05 question round).
- T05: the Admin can edit ever-Published content with a Correction; Editors cannot. This superseded
  ADR-004, which had closed Published content to everyone.
- Slides: Dorotea uses 6/12 (slide 13) not 7/12; attendee Post becomes a FAQ; Sancho shows II.10 as on the
  slide header with no seeded Correction; slide-17 claims and Reader paths kept.

## Q2. Where the AI drifted or invented, and what caught it

Manual 6.5 wants one real instance. Candidates, all documented:
1. **Invented scholarship in the seed (T08).** The first seed contained readings of Ginés, Dorotea and
   Canario, an English gloss of the Sancho quotation, a "what it asks" column and Reader-path advice, none
   of it from your material. Caught by the `/code-review` Spec sub-agent (comment on issue #9). Fix: cut to
   supported facts, then replaced with the real text from your 17 slides.
2. **Handover race (T07).** Two simultaneous handovers could leave two Admins or an inactive one. Caught by
   the Spec reviewer. Fix: `begin immediate`, guarded updates, rowcount check, unique index `one_admin`.
3. **Crafted Correction on a Draft (T05).** A forged note on a never-Published Draft would have been
   stored and shown publicly on first Publish. Caught by the Spec reviewer.
4. **The assistant misreported its own work (session 10, 00:34).** It said "Both are written" for ADR-003
   and the research terms when neither was; you had rejected the ADR write. It corrected itself next turn
   ("Correction to my last message"). Candidate for the README "one real model failure".
5. **ADR-004 contradicted the spec** (closed Published content for the Admin). You overrode it during T05;
   it is marked superseded by ADR-003.
6. **Your slides disagree with each other:** Dorotea 7/12 (slide 16 table) vs 6/12 (slide 13); Sancho
   chapter II.10 (header) vs II.33 (footer/grill answer 24). Found while seeding. **YOURS:** how you felt
   about resolving it, and that the live site now says II.10 against your own grill answer.
7. **Admin was unstyled and linked to dead URLs** (stylesheet 404, header link 404). Found by looking at
   the screenshots, not by tests. Fixed in `c7404cf`.

Other smaller catches in commit history: stale empty `cms.db` broke T00 tests after a schema change;
nav tie-break sorted accented titles wrongly; `javascript:` link test was wrong because markdown-it
already refuses such links.

## Q3. Skills, prompts and resources used, and why

- Skills: `/research` (CMS field research), `/grill-with-docs` (grilling + domain-modeling), `/to-spec`,
  `/to-tickets`, `/implement` (tdd then code-review), `/code-review` (two parallel sub-agents: Standards
  and Spec). Per-ticket review comments are on issues #2-#9, each posted before its closing commit.
- Scripts: `scripts/phase3.sh`, `scripts/phase4.sh` (ticket runner), `scripts/usage_report.py`,
  `scripts/check_submission.py` (now 18 of 22; the four left are report, AI Use Statement, two tags).
- Resources: your CMS field notes (`notes/cms-field-notes.md`, WordPress Playground), client brief, the
  17-slide TSLL deck (poppler was installed to read the PDF, session 10), the manual and rubric.
- Real prompts you used (candidates to quote in the README, verbatim from transcripts):
  - "accept all eight recommendations but use my human answers where possible instead of your
    AI-genereated recommendations ..." (session 10, 00:25)
  - "iterate over each using AskUserQuesions tool with your Recommendation, my previous handwritten
    response, other possible reponses and a free response where i can type a free text responses"
    (session 10, 00:27)
  - "use AskUserQuestion tool to iterate over these open slide questions" (this session)
- **YOURS:** why those skills and not others; what you'd skip next time.

## Q4. What next, and what the budget data says

Plan (`notes/token-budget-plan.md`) vs ledger (`uv run python scripts/usage_report.py`; spend sums
increases of the 5-hour meter and ignores resets; ledger has 120 rows, 2026-11-14 to 2026-12-12 UTC):

| Stage | Plan (5h window) | Actual 5h | Actual weekly | Model used | Planned model |
|---|---|---|---|---|---|
| research | 5% | 11% | 1% | Opus 5.5 medium | Haiku 5.5 low |
| grill + spec + tickets | 25% | 15 + 11 + 6 = 32% | 2 + 2 + 0 = 4% | Opus 5.5 high | Opus 5.5 high |
| T01-T07 (implement + review) | 20% per ticket, 140% total | 12% total (about 1.7% each) | 3% | Sonnet 5.5 medium | Sonnet 5.5 medium |
| T08 | 20% | 16% | 2% | Sonnet 5.5 medium | Sonnet 5.5 medium |
| Exercise A/B | not planned | 1% + 7% | 0 + 1% | Opus 5.5 | |

- Whole ledger: 88% of a 5-hour window and 11% of the weekly cap. Plan said about 210% (3 windows) and
  about 40% weekly. Actual was well under; the ledger's "average weekly cost per ticket" line says 0.6%.
- The plan's named first cut, "`/code-review` on medium instead of high", never happened: ticket
  sessions ran at medium throughout and reviews ran inside the ticket sessions, so review cost is not
  separable in the ledger.
- Research ran on Opus medium, not Haiku low as planned: a plan deviation, and it cost 11% against 5%.
- **Caveats to be honest about (check before you cite):**
  - T01-T07 each show only 2-4 logged turns spanning 1-5 minutes, far less than the plan's 15% + 5%. The
    ledger logs per turn; I do not know why the ticket sessions are so short in it (runner script?).
    **YOURS:** explain what actually happened.
  - T08 (22 turns, 16%) also absorbs everything after the ticket: slide seeding, redeploys, admin links,
    screenshots. The phase file stayed `T08`. T08 context reached 89% before compaction (compaction-log
    row: 2026-12-12 01:49, auto).
  - The "ctx" figure peaks: research 50%, T07 58%, T08 89%. Manual 6.4 says to compact at 60%; T08 went
    past that.
- Next (candidates only): admin header should show the site title; mobile layout of the content list;
  the Related page delete rule; a Correction demo that is not on Sancho; translation experiments from the
  "next study" Post. **YOURS:** what you actually want.

## Numbers for quick reference

- Commits: 50 in `git log`; tickets T01-T08 each have a `T0N:` commit and a closing `Closes #N`.
- Tests: 166 passing (`uv run pytest -q`). Test files `tests/test_t01_auth.py` to `test_t08_seed.py`,
  plus `test_admin_links.py` (relative-link tests) and the T00 tests, which stayed untouched.
- Deploys: gh-pages builds `3f88ae2`, `32fef32`, `5674205` (latest), all status built.
- Results table on the live site: Discourse/epistemics 43/2/3, Interpretive framing 39/6/3,
  Propositional semantics 34/4/10, Interactional pragmatics 30/12/6, Rhetorical form 22/19/7,
  Voice/register 20/25/3 (n = 48).

## Still to do by you (checker: 18 of 22)

- The report itself and the README Generative AI Use Statement (models, skills, two quoted prompts, one
  real failure, a Backends used table: all Anthropic, Opus 5.5 and Sonnet 5.5, per the ledger).
- Tags `mp2-mvp` and `mp2-final`, then push tags.
- Create `.env` and a local `cms.db` if you want to run the console yourself.
- Fix "Nicolas" on the slides (the grill glossary says Nicholas).
- Spec issue #1 is still open.
- Submission email: subject `IPHS400 MP2 Stage 2 — First Last`, repo URL, Pages URL, tag, report attached.

## Your answers (AskUserQuestion, 2026-12-11)

- **Short T01-T07 sessions:** "I used answers/responses I had previously handwritten." (Your words; the
  report can say the handwritten grill/spec answers made the tickets quick. The ledger still shows 2-4
  turns per ticket.)
- **Drift story for Q2:** invented scholarship in the T08 seed, caught by the Spec reviewer (issue #9).
- **README "one real model failure":** the same T08 invented-scholarship instance.
- **Sancho chapter:** you chose to change it back. The seed now publishes Sancho with the slide's II.10,
  then corrects it to "II.33, about the II.10 ruse" with a Correction note. (Edited locally, tests pass,
  not committed or redeployed. The live site still shows II.10 until you ask for a redeploy.)
- **README prompts:** "accept all eight recommendations but use my human answers where possible ..." and
  "iterate over each using AskUserQuesions tool with your Recommendation, my previous handwritten
  response, other possible reponses and a free response ..." (session 10).
- **Report Q4, what next:** admin polish (site title in the admin header, mobile layout of the content list).
- **"Nicolas" on the slides:** leave it.
- **Tags and .env:** you want exact commands (below).

## Commands for you (use the `!` prefix to run them in the session, or a normal terminal)

Local console (clean clone):
    uv sync
    cp .env.example .env          # then edit .env: set CMS_SECRET_KEY, CMS_ADMIN_PASSWORD, CMS_EDITOR_PASSWORD
    set -a; source .env; set +a
    uv run python scripts/seed_demo.py
    uv run cms serve              # http://localhost:8000/login

Tags (run mp2-final only after the report and README AI Use Statement are written and committed):
    uv run python scripts/check_submission.py --stage 2
    git tag mp2-mvp && git tag mp2-final
    git push --tags

(Stage 1's `mp2-mvp` is credited whenever the tag exists before the Stage 2 deadline.)
