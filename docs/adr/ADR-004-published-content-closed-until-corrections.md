# ADR-004: Ever-Published content is closed to editing until Corrections exist

Status: superseded by T05 (2026-12-11): the Admin can now edit ever-Published
content with a required Correction; Editors stay blocked. Kept for the record; see ADR-003.

The spec lets the Admin edit anything, but only with a dated Correction note
(ADR-003). Corrections arrive in a later ticket. Until then the content module
refuses every edit of anything ever Published, for the Admin too, so no finding
can change silently. The slug check in `update_item` is a second guard that
stays in force when that block is lifted.

When Corrections land: let the Admin edit ever-Published items, require the note
on every save, keep Editors blocked, and replace the 403 in the slug-lock test
with a refusal of the slug change itself.
