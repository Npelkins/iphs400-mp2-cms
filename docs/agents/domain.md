# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

> **This repo's glossary is `CONTEXT.md`, not `GLOSSARY.md`.** It keeps the legacy name because the course rubric (S1.2, A2) and `scripts/check_submission.py` grade that file by name. Never rename it or create a `GLOSSARY.md`; `/domain-modeling` and `/grill-with-docs` write terms into `CONTEXT.md`.

## Before exploring, read these

- **`CONTEXT.md`** at the repo root.
- **`docs/adr/`**: read ADRs that touch the area you're about to work in.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) fills them in lazily when terms or decisions actually get resolved.

## File structure

Single-context repo:

```
/
├── CONTEXT.md
├── docs/adr/
│   ├── ADR-001-local-admin-static-public.md
│   └── ADR-002-stack.md
└── app/
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `CONTEXT.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-002 (stack), but worth reopening because…_
