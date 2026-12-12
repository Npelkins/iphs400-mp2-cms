# IPHS 400 — Mini-Project #2 starter (Web CMS)

Click **Use this template** → name your repo **`iphs400-mp2-cms`** → make it **Public**.
Do not fork: a fork arrives without an Issues tab, and your tickets live in Issues.

## Start here

1. `docs/manual_iphs400_mp2-web-cms_20260922.md` — the manual. Read Part 0 and Part 1 first.
2. `docs/mp2-grading-rubric_20260922.md` — how you are graded. Read it **before** you build or revise.
3. `docs/mp2-setup_context-threshold-hook_20260922.md` — Exercise A, in Part 4 of the manual.

## Run locally

Needs Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cp .env.example .env                # then edit: a long CMS_SECRET_KEY and your own passwords
set -a; source .env; set +a         # the app and the seed read these from the environment
uv run python scripts/seed_demo.py  # creates cms.db with the users and the study content
uv run cms serve                    # http://localhost:8000/login
```

Sign in as `admin@example.test` with `CMS_ADMIN_PASSWORD`, or `editor@example.test` with
`CMS_EDITOR_PASSWORD`. Tests: `uv run pytest`.

## The TSLL 2026 site in three commands

```bash
uv run python scripts/seed_demo.py   # users + the study's Pages, Posts, one Draft, one Correction
uv run cms publish                   # render Published content into site/
uv run cms deploy                    # push site/ to the gh-pages branch
```

Public URL (GitHub Pages, once `cms deploy` has run and Pages is set to `gh-pages` / root):
<https://npelkins.github.io/iphs400-mp2-cms/>

The seed reads `CMS_ADMIN_PASSWORD` and `CMS_EDITOR_PASSWORD` from `.env`; the site title
comes from `CMS_SITE_TITLE`. Running the seed twice adds nothing.

## What is here

```text
.claude/hooks/     the context meter and usage ledger (Exercise A lives in ctx_guard.py)
scripts/           usage_report.py (Exercise B lives in spend()), check_submission.py, seed_demo.py
tests/             the exercise tests, plus helpers such as client_as("editor")
app/, templates/   the T00 skeleton — every CMS feature is yours to build
docs/adr/          two example decision records
```

Two functions are deliberately unfinished and their tests fail until you write them:
`decide()` in `.claude/hooks/ctx_guard.py` and `spend()` in `scripts/usage_report.py`.
Both are graded in Stage 2. Use `/tdd`, as the manual says.

## Deadlines

Stage 1 (`mp2-mvp` tag): Tue Sep 29, 2:40 pm Eastern. A preliminary checkpoint, past and ungraded; its 15 points are credited for the tag.
Stage 2 (`mp2-final` tag): the final, graded submission, due Thu Oct 15, 2:40 pm Eastern, grace until Fri Oct 16, 2:40 pm. The first round (due Oct 6) was graded and returned on Oct 8; the deadline was extended so you can revise after feedback, and one revised `mp2-final` by Oct 15 replaces the earlier grade.
MP2plus (optional extra credit): assigned Sun Oct 11, due Tue Oct 20, 2:40 pm Eastern, grace until Wed Oct 21, 2:40 pm. Each exercise is worth 5–10 points, added to your MP2 grade, up to +30.
MP2 is graded as a score out of 100, scaled to 5% of the course grade.

Run `uv run python scripts/check_submission.py --stage 2` before you submit.

## Generative AI Use Statement

**Models.** Claude Opus 5.5 (research, grill, spec, tickets, Exercises A and B) and Claude Sonnet 5.5
(the eight tickets, T01 to T08, each with its `/code-review`), all through Claude Code. Anthropic only.
The `/status` base URL was never non-Anthropic.

**Skills.** `/research`, `/grill-with-docs` (with `grilling` and `domain-modeling`), `/to-spec`,
`/to-tickets`, `/implement` (which calls `tdd`), and `/code-review` (two parallel sub-agents, Standards
and Spec). Each ticket has its review comment on its GitHub issue (#2 to #9).

**Two prompts I really sent** (grill session, 2026-12-12 UTC):

> accept all eight recommendations but use my human answers where possible instead of your
> AI-genereated recommendations to be sure to get a higher grade for human input (not penalized for
> GenAI responses/RETURN)

> iterate over each using AskUserQuesions tool with your Recommendation, my previous handwritten
> response, other possible reponses and a free response where i can type a free text responses

**One real model failure.** 
In T08, since the model had access to the original slides yet had not read or consulted them, it hallucinated scholarly-sounding commentary with feigned confidence. Only one of the many guesses ended up turning out correct: the Ginés: 'alcurnia' to 'apellido.' Meanwhile, the Sancho, Dorotea, and Canario scene guesses were incorrect. So the AI wrote relevantly and within the general requests, but its lack of research/reading the required docs led it to not use all of its resources, which in this case were necessary for writing the information. For instance, it had thus glossed Early Modern Spanish 'riñas' as en 'quarrels,' unlike the original slides, wherein the same word had been glossed as 'scoldings.' This is but one example, but I wish not to bore with too many details. This major issue was caught by the `/code-review`.

**What I wrote myself.** 
I wrote the entire slide presentation, which drove most of the answers and content. In addition, I modified or entered new decisions and responses to open questions & decisions using AskUserQuestion tool while iterating over questions. This includes the handwritten grill answers, which I wrote rather than relying on the model for, as well as a great many corrections, and putting the Sancho correction back into the report, after I had chosen to remove it when asked. This is because I had changed my mind after this decision. Another instance of a correction is changing the '7/12' Dorotea into '6/12,' alongside an FAQ post that hallucinated the anecdote of an attendee asking a particular question---rather than just putting in the FAQ question verbatim as would be most truthful.

**What I would not trust it with.** 
I would not trust it with detailed domain-expert scholarly research, such as interpreting these complex & subtle passages itself. Particularly, literature from centuries ago in a non-English language that may require close analysis and domain expertise. The language model used is good enough to present scholarly analysis with high confidence, which could confuse or mislead human readers.

### Backends used

| Provider | Model | Used for | Tickets |
|---|---|---|---|
| Anthropic | Claude Opus 5.5 | research, grill, spec, tickets, exercises | none |
| Anthropic | Claude Sonnet 5.5 | implementation and code review | T01 to T08 |

I never switched providers, so no commit carries a `Backend:` trailer.
