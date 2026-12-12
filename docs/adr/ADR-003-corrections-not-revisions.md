# ADR-003: Published findings change only through public Corrections, not revision history

**Status:** accepted
**Date:** 2026-12-11

## Context

The client brief says findings "should not be alterable (or there should be an audit
trail of such)". The site reports scored results (n = 48 rewrites) that conference
readers may cite, and the slides already hold errors that will need fixing after
publication (the Sancho scene is headed II.10 but is in II.33). Most CMSes answer
this with a revision history of every save; static generators leave it to git.

## Decision

Any change to content that was ever **Published** requires a dated **Correction**
note, enforced by the system, not remembered by the **Admin**. That covers editing
it while **Published** and changing it after **Unpublishing** and then republishing.
Each Correction is shown on the public **Page** or **Post** it changed. The CMS keeps
no revision history. Only the **Admin** can edit content that was ever **Published**.

## Considered options

- **Revision history (WordPress, Drupal).** Records everything, but the record lives
  in the local database that readers never see, so it does nothing for the reader's
  trust. It also adds a second content table and a diff view to a two-week build.
- **Correction notes the Admin types by hand into the Markdown.** This was the
  first answer in grill prep. It was rejected because one forgotten note turns a fix
  into exactly the silent change the brief forbids.
- **Freeze published findings entirely.** This is too strict: known errors could only
  be fixed by deleting the page and making a new one, which breaks its slug.

## Consequences

- The edit form for anything ever Published has a required Correction field. A typo
  fix still needs a note ("Typo fixed").
- Unpublish, edit and republish cannot be used to dodge a Correction.
- The text before a correction is recoverable only from the `gh-pages` git history,
  not from the CMS. Moving to revision history later means migrating Corrections
  into it, which is why this is an ADR.
