# IPHS 400 MP2 report: a small CMS for the TSLL 2026 Sancho Panza study

Nicholas Pechon-Elkins · 2026-12-11 · repo https://github.com/Npelkins/iphs400-mp2-cms · site https://npelkins.github.io/iphs400-mp2-cms/

> OUTLINE ONLY. Every bullet is a fact or a prompt for you. Turn each into your own sentences, cut what
> you don't need, and delete these notes and every "YOU:" line before you submit. Target 1-2 pages.
> Sources for each fact are in `notes/report-raw-material.md`.

## 1. What I built, and which grill decisions were mine

- What it is (one or two sentences, your words): a local admin console (FastAPI, Jinja, SQLite) that
  writes content; `cms publish` renders only Published content to static `site/`; `cms deploy` pushes to
  GitHub Pages. The console never goes on the public internet.
- Who it is for: you, presenting your TSLL 2026 study of how ChatGPT, Claude and Gemini read ambiguous
  early modern Spanish scenes in Don Quixote, with an assistant who drafts.
- Size: 8 tickets (#2 to #9), 166 passing tests, about 1,500 lines of app code.
- Roles: one Admin (publishes, edits Published content) and Editors (write and edit their own Drafts).
- Decisions that were mine (pick 3 to 5; say why each one):
  - Corrections, not revisions (ADR-003): any change to ever-Published content needs a dated public note,
    and there is no revision history. The three options I rejected are in the ADR.
  - "Any save" rule: even a nav-order or Related-page change needs a Correction.
  - Only a Published Page can displace the home page.
  - The Admin can edit ever-Published items with a Correction; Editors cannot (this overrode ADR-004).
  - Translation keeps two meanings in the glossary.
  - Slides win over the model's guesses: Dorotea 6/12, Sancho shown first as II.10 then corrected to
    II.33, the attendee question rewritten as a FAQ.
- How I made them mine (this is the human-input point the rubric looks for): I asked to use my
  handwritten prep answers instead of the model's recommendations, and had every question asked one by
  one with my earlier answer, the recommendation, alternatives and a free-text box.
- YOU: one decision where your answer and the model's recommendation differed, and what you said.

## 2. Where the AI drifted or invented, and what caught it

- The instance (T08 seed): the first seeded text contained readings of Ginés, Dorotea and Canario, an
  English gloss of the Sancho quotation, a "what it asks" column and Reader-path advice that nothing in
  my material supported.
- What caught it: the `/code-review` Spec sub-agent (comment on issue #9). Not the tests (they were green)
  and not me on first read.
- Fix: cut to supported facts, then replaced with the real text from my 17 slides.
- Why it was hard to see (your angle): fluent, plausible, scholarly-sounding text.
- YOU: what you felt when you read the reviewer's finding, and what you would check next time.
- Other catches, one line each if there is room:
  - Handover race (T07): two simultaneous handovers could leave two Admins. Fixed with `begin immediate`
    and a unique index.
  - Forged Correction note on a Draft (T05) would have shown publicly on first Publish.
  - My own slides disagreed (Dorotea 7/12 vs 6/12; Sancho II.10 vs II.33), found while seeding.
  - The assistant once said ADR-003 and the research terms were written when neither was; it corrected
    itself on the next turn.
  - The admin was unstyled and its links 404'd; found by looking at screenshots, not by any test.

## 3. Skills, prompts and resources, and why those

- Skills in order: `/research`, `/grill-with-docs`, `/to-spec`, `/to-tickets`, `/implement` (tdd then
  review), `/code-review` (Standards and Spec in parallel).
- Why: the grill and spec made the decisions mine before any code; the ticket loop kept one ticket per
  session; the two-axis review is what caught the drift above.
- Prompts that mattered (quoted in the README too):
  - "accept all eight recommendations but use my human answers where possible ..."
  - "iterate over each using AskUserQuesions tool ..."
- Resources: field notes from WordPress Playground, the client brief, the 17-slide TSLL deck (read with
  poppler), the manual and rubric, `CONTEXT.md` (26 terms) and ADR-003.
- Scripts: `phase4.sh` (ticket runner), `usage_report.py`, `check_submission.py`.
- YOU: one skill you would skip next time, and one you would use earlier.

## 4. What I would add next, and what the budget data told me

- Next (your pick): admin polish, meaning the site title in the admin header and a better mobile layout
  for the content list. YOU: one more item if you have one.
- The plan (`notes/token-budget-plan.md`): about 210% of a 5-hour window (3 windows), about 40% of the
  weekly cap.
- The ledger: 88% of a 5-hour window and 11% of the weekly cap, 120 rows.
- By stage (plan vs actual, 5-hour window):
  - research: planned 5% on Haiku low, actual 11% on Opus medium.
  - grill + spec + tickets: planned 25%, actual 32% (15 + 11 + 6).
  - implementation: planned 20% per ticket (about 140% for T01 to T07), actual 12% total for T01 to T07,
    16% for T08.
- What the data says (your words): planning on Opus cost more than planned, implementation on Sonnet far
  less, because the decisions were already written down. YOU: what you would budget differently.
- Caveats to state honestly:
  - T01 to T07 show only 2 to 4 logged turns each. My explanation: I used the answers I had handwritten.
  - T08 absorbs later work (slides, redeploys, admin links); its context reached 89% before compaction.
  - The plan's first cut, "review on medium instead of high", never happened; reviews ran inside the
    ticket sessions, so their cost is not separate in the ledger.
- A decision I regret (required by the manual's "include the specific"): YOU. Candidates from the record:
  seeding Sancho as II.10 against my own grill answer, which I then reversed; research on Opus not Haiku;
  letting T08 run past 60% context before compacting.
