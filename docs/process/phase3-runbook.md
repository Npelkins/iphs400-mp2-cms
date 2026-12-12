# Phase 3 runbook: grill, spec, tickets (one unbroken window)

Manual 6.1–6.2, plan Phase 3. About 60–90 minutes. Budget plan: Opus 5.5 at high
effort, about 25% of a 5-hour window.

## Before you start
- [ ] `notes/grill-prep.md` answered, at least sections A–F and G.
- [ ] `notes/cms-research.md` exists (vocabulary to skim, not to paste).

## 1. Start the session

```bash
cd ~/code/iphs400-mp2-cms
scripts/phase3.sh start
```

This runs the pre-flight checks (notes complete, grill prep answered, no stray
transcript, `gh` logged in, no spec or tickets yet). Then it sets the phase to
`grill` and launches Claude on Opus at high effort with the kickoff prompt
below already sent. A fresh session needs no `/clear`.

```text
/grill-with-docs I am building a small CMS for a site presenting my TSLL 2026 research on how LLMs read ambiguous early modern Spanish scenes in Don Quixote, run by me with an assistant who drafts. Here are my field notes: notes/cms-field-notes.md and my brief: notes/client-brief.md. The 7 required capabilities are in the manual; help me decide what they mean for this client.
```

Do **not** point the grill at `notes/grill-prep.md`. Your answers need to appear
in the transcript as your replies (rubric A1), so type or paste them answer by
answer, adapting each to the exact question asked.

**During the grill:**
- Answer with a concrete fact: a scene, a person, a number from the slides.
- Override the recommended answer at least twice, and say why each time.
- Keep `CONTEXT.md` open beside the terminal. Use your own words for terms.
- Stop when section F of the prep file (post, page, who does what, publishing,
  out of scope) has firm answers.

## 2. Spec (same window)

```text
! echo spec > .claude/state/phase
/to-spec
```

Run `! python3 scripts/pipeline_check.py --decisions` to see which of your
grill-prep decisions the spec mentions (a `?` means read that part yourself).
Open the spec issue on GitHub. Fix anything you did not decide. Rubric S1.4
wants the 7 capabilities **in your words**, so rewrite that section yourself.

## 3. Tickets (same window)

```text
! echo tickets > .claude/state/phase
/to-tickets
```

Expect 7–9 issues labelled `ticket`. Each should be a vertical slice: model,
route, template and test.

## 4. Exit, then check

```text
/exit
```

`/exit` saves the transcript. Then, in the terminal:

```bash
scripts/phase3.sh finish
```

It runs `pipeline_check.py --decisions` and lists the files to commit (the
transcript, `CONTEXT.md`, any ADRs, and the ledger).
