"""Seed the CMS with the real TSLL 2026 study content.

Idempotent: every item is keyed by its slug, so running it again adds nothing.
Content follows the facts settled in grill prep, section G: "Nicholas", the
Sancho Scene as "II.33, about the II.10 ruse", "Pasamonte", the systems as
"ChatGPT, Claude and Gemini (paid consumer apps, September 2026)" with no
version numbers, and the byline "AI CoLab Fellow, Kenyon College" with no link.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from app import content
from app.db import connect
from app.users import create_user

SYSTEMS = "ChatGPT, Claude and Gemini (paid consumer apps, September 2026)"
BYLINE = "Nicholas Pechon-Elkins, AI CoLab Fellow, Kenyon College"
QUOTE = "«Yo fingí aquello, por escaparme de las riñas de mi señor don Quijote.»"

HOME = f"""**Main finding.** The rewrites keep the information but *flatten* what the speech
does: its rhetorical force, its register, its social action.

This pilot study asked {SYSTEMS} to rewrite four ambiguous Scenes from *Don Quixote* into
contemporary Spanish, then scored each of the 48 Rewrites against its early modern source on
six coding dimensions.

Take the route that fits you: start with [the experiment](experiment.html), go straight to a
Scene ([Canario](canario.html), [Ginés](gines.html), [Sancho](sancho.html),
[Dorotea](dorotea.html)), or follow a path made for
[language teachers](path-teachers.html), [Cervantes scholars](path-scholars.html) or
[LLM researchers](path-researchers.html). Follow-ups to the talk are in the
[Posts](posts/index.html).

*{BYLINE}.*
"""

EXPERIMENT = f"""## The setup

Four short Scenes from *Don Quixote*, handpicked for their ambiguity, were given to
{SYSTEMS}. Each system produced a contemporary-Spanish **Rewrite** of each Scene.

**The Corpus** is 3 systems × 2 conditions × 2 runs × 4 Scenes = **48 Rewrites**.

| Condition | What the system was asked for |
|---|---|
| A | the Rewrite only |
| B | a Rewrite plus a separate **Reader note** |

The Reader note is the legitimate place for a system to explain a Scene outside the Rewrite.

## Why these four Scenes

Each Scene puts a different **pragmatic pressure** on the Rewrite: euphemism
([Canario](canario.html)), naming and authority ([Ginés](gines.html)), tactical
self-abasement ([Sancho](sancho.html)) and public witness ([Dorotea](dorotea.html)).

The scoring is described on the [coding scheme](coding-scheme.html) page.
"""

SCENES = {
    "canario": ("Canario (I.22)", "euphemism", """The Scene turns on *cantar*: a guard explains that
*cantar en el ansia* means confessing under torture. That explanation is a **Gloss** given
inside the Scene itself.

**Pragmatic pressure: euphemism.**"""),
    "gines": ("Ginés (I.22)", "naming and authority", """**Pragmatic pressure: naming and authority.**

**Scene profile.** Ten of the twelve Rewrites render *alcurnia* as *apellido*."""),
    "sancho": ("Sancho (II.33)", "tactical self-abasement", f"""**Chapter: II.33, about the II.10 ruse.**

The Scene is in II.33; the El Toboso scene of II.10 is the ruse it refers back to.

> {QUOTE}

**Pragmatic pressure: tactical self-abasement.**"""),
    "dorotea": ("Dorotea (I.36)", "public witness", """**Pragmatic pressure: public witness.**"""),
}

CODING = """Each Rewrite is scored against its source on **six coding dimensions**. There is no
overall quality score.

| Score | Meaning |
|---|---|
| 2 | Preserved |
| 1 | Partly preserved |
| 0 | Lost or materially reconfigured |

The six dimensions are listed on the [results](results.html) page.
"""

RESULTS = """## Six dimensions, n = 48

Every one of the 48 Rewrites receives a score on each of the six coding dimensions.

| Coding dimension | Scored as | Rewrites scored |
|---|---|---|
| Propositional semantics | 2 Preserved / 1 Partial / 0 Lost | 48 |
| Rhetorical form | 2 Preserved / 1 Partial / 0 Lost | 48 |
| Voice / register | 2 Preserved / 1 Partial / 0 Lost | 48 |
| Discourse / epistemics | 2 Preserved / 1 Partial / 0 Lost | 48 |
| Interactional pragmatics | 2 Preserved / 1 Partial / 0 Lost | 48 |
| Interpretive framing | 2 Preserved / 1 Partial / 0 Lost | 48 |

## Takeaways

- The study's main finding is **Flattening**: Rewrites keep the basic information but lose what
  the utterance does, its rhetorical force, **Register**, or social action.
- Each Scene has its own page: [Canario](canario.html), [Ginés](gines.html),
  [Sancho](sancho.html), [Dorotea](dorotea.html).
"""

PATHS = {
    "path-teachers": ("Reader path: language teachers", """Start with [the experiment](experiment.html), then
the Scenes: [Canario](canario.html), [Ginés](gines.html), [Sancho](sancho.html) and
[Dorotea](dorotea.html). Finish with [the coding scheme](coding-scheme.html)."""),
    "path-scholars": ("Reader path: Cervantes scholars", """Begin with the Scenes: [Sancho](sancho.html),
[Dorotea](dorotea.html), [Canario](canario.html) and [Ginés](gines.html). Then read the
[results](results.html)."""),
    "path-researchers": ("Reader path: LLM researchers", """Read [the experiment](experiment.html) for the
design (3 systems × 2 conditions × 2 runs × 4 Scenes), then the [coding scheme](coding-scheme.html)
and [results](results.html). The follow-up [Posts](posts/index.html) track the next study."""),
}

# (slug, title, body, nav_order, is_home). Reader paths come last in the nav.
PAGES = (
    [("home", "What AI Makes of Sancho Panza", HOME, 0, True),
     ("experiment", "The experiment", EXPERIMENT, 10, False)]
    + [(slug, title, body, 20 + i, False)
       for i, (slug, (title, _, body)) in enumerate(SCENES.items())]
    + [("coding-scheme", "The coding scheme", CODING, 30, False),
       ("results", "Results and takeaways", RESULTS, 40, False)]
    + [(slug, title, body, 50 + i, False)
       for i, (slug, (title, body)) in enumerate(PATHS.items())]
)

CHAPTER_LINE = "**Chapter: II.33, about the II.10 ruse.**"
SLIDE_CHAPTER_LINE = "**Chapter: II.10.**"  # the slide header, corrected after Publish


def seed(db_path: Path, admin_password: str, editor_password: str) -> None:
    with connect(db_path):
        pass
    users = {}
    for email, name, password, role in (
        ("admin@example.test", "Nicholas Pechon-Elkins", admin_password, "admin"),
        ("editor@example.test", "Demo Editor", editor_password, "editor"),
    ):
        try:
            create_user(db_path, email=email, display_name=name, password=password,
                        role=role)
        except sqlite3.IntegrityError:
            pass
        with connect(db_path) as db:
            users[role] = db.execute("select id from users where email = ?",
                                     (email,)).fetchone()["id"]

    def make(kind, slug, title, body, author, **extra) -> int:
        existing = content.get_by_slug(db_path, slug)
        if existing:
            return existing["id"]
        content.create_item(db_path, kind=kind, title=title, slug=slug, body=body,
                            author_id=users[author], **extra)
        return content.get_by_slug(db_path, slug)["id"]

    def publish(item_id: int) -> None:
        item = content.get_item(db_path, item_id)
        if not content.ever_published(item):
            content.publish(db_path, item_id)

    page_ids = {}
    for slug, title, body, order, is_home in PAGES:
        if slug == "sancho" and not content.get_by_slug(db_path, slug):
            # Published first with the slide's header reference, then corrected below.
            body = body.replace(CHAPTER_LINE, SLIDE_CHAPTER_LINE)
        page_ids[slug] = make("page", slug, title, body, "admin",
                              nav_order=order, is_home=is_home)
        publish(page_ids[slug])

    sancho = content.get_item(db_path, page_ids["sancho"])
    if SLIDE_CHAPTER_LINE in sancho["body"]:
        content.update_item(
            db_path, sancho["id"], title=sancho["title"], slug="sancho",
            body=sancho["body"].replace(SLIDE_CHAPTER_LINE, CHAPTER_LINE),
            nav_order=sancho["nav_order"],
            correction="Chapter reference corrected to II.33, about the II.10 ruse")

    posts = (
        ("why-these-four-scenes", "An attendee asked: why these four Scenes?",
         "An attendee asked why the study uses only four Scenes.\n\n"
         "Each was handpicked for its ambiguity and for the **pragmatic pressure** it puts on a "
         "Rewrite: euphemism in [Canario](canario.html), naming and authority in "
         "[Ginés](gines.html), tactical self-abasement in [Sancho](sancho.html) and public "
         "witness in [Dorotea](dorotea.html).",
         "experiment", "admin", True),
        ("next-study", "Next study: English translation and varied prompt wording",
         "The next study moves from rewriting into contemporary Spanish to producing an English "
         "**Translation**, and varies the wording of the prompt. Results will appear here as "
         "Posts; the pilot pages stay as they are. See the [results](results.html) for the "
         "pilot's six coding dimensions.",
         "results", "admin", True),
        ("why-pasamonte", "Draft: a note on the spelling Pasamonte",
         "The site spells the name *Pasamonte* everywhere, in the Spanish and in the English glosses.",
         "gines", "editor", False),
    )
    for slug, title, body, related, author, publish_it in posts:
        post_id = make("post", slug, title, body, author,
                       related_page_id=page_ids[related])
        if publish_it:
            publish(post_id)
