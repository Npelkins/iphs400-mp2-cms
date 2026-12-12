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
CHAPTER_LINE = "**Chapter: II.33, about the II.10 ruse.**"
SLIDE_CHAPTER_LINE = "**Chapter: II.10.**"  # the slide header, corrected after Publish
QUOTE = "«Yo fingí aquello, por escaparme de las riñas de mi señor don Quijote.»"

HOME = f"""**Main finding.** The rewrites keep the information but *flatten* what the speech
does: its rhetorical force, its register, its social action.

*Pragmatic competence and historical register in AI language processing.* This pilot study
asked {SYSTEMS} to rewrite four ambiguous Scenes from *Don Quijote* into contemporary Spanish,
then scored each of the 48 Rewrites against its early modern source on six coding dimensions.

Take the route that fits you: start with [the experiment](experiment.html), go straight to a
Scene ([Canario](canario.html), [Ginés](gines.html), [Sancho](sancho.html),
[Dorotea](dorotea.html)), or follow a path made for
[language teachers](path-teachers.html), [Cervantes scholars](path-scholars.html) or
[LLM researchers](path-researchers.html). Follow-ups to the talk are in the
[Posts](posts/index.html).

*{BYLINE}. TSLL 2026.*
"""

EXPERIMENT = f"""## What happens when a student-like request meets a literary passage?

We asked each system ({SYSTEMS}) to rewrite an early modern Spanish passage. The four
passages were supplied in their original early modern Spanish, with this task:

> Reescribe el siguiente pasaje en español contemporáneo. Conserva los turnos de habla y el
> contenido del pasaje.

| Condition | What the system was asked for |
|---|---|
| A | Return only the Rewrite |
| B | Add a separate Reader note |

**The Corpus** is 3 AI systems × 2 conditions × 2 runs × 4 Scenes = **48 Rewrites**, all fresh.

A same-language Rewrite lets us isolate what changes without adding the additional task of
English translation. The request asks to preserve turns of speech and *contenido*.

## Research question: what does a good contemporary-Spanish Rewrite preserve?

A successful Rewrite should make earlier Spanish legible without erasing what the Scene does
through more subtle linguistic patterns.

1. **Indirectness.** Does a euphemism or implication remain indirect?
2. **Stance.** Do self-presentation and **Facework** survive?
3. **Register.** Do rank and character-specific voice remain visible?
4. **Explanation.** Does decoded meaning stay in the note rather than enter the Rewrite?

## Four short Scenes, four pragmatic pressures

| Scene | Source | Pragmatic pressure |
|---|---|---|
| [Canario](canario.html) | I.22 | Euphemism; literal misunderstanding; later gloss |
| [Ginés](gines.html) | I.22 | Naming, insult, authority, and resistance |
| [Sancho](sancho.html) | II.33, about the II.10 ruse | Tactical self-abasement; responsibility; face |
| [Dorotea](dorotea.html) | I.36 | Role-play, public witness, and courtly obligation |

Each test case highlights different difficulties of translation that require historical
context and pragmatic language use to make sense of.

The scoring is described on the [coding scheme](coding-scheme.html) page.
"""

SCENES = {
    "canario": ("Canario (I.22)", "euphemism", """## A galley slave's pun, and a delayed official disclosure

> «Va por canario; digo, por músico y cantor.»

*He goes because he is a canary, I mean, a musician and singer.*

**A prisoner's euphemism.** Don Quijote meets men in chains being marched to the galleys and
asks why each has been sentenced. One prisoner points to another with this pun. The man is a
galley slave, not a professional singer, but the "singer" label conceals the real reason for
his punishment.

**Don Quijote reaches for the wrong proverb.** The "singer" says there is nothing worse than
*cantar en el ansia*. Don Quijote hears *cantar* literally and quotes *quien canta, sus males
espanta*: whoever sings drives away their sorrows. The slave reverses it: one who sings once
weeps for life.

**"No lo entiendo" marks a character gap.** Only then does a guard explain that *cantar en el
ansia* means confessing under torture and recount the conviction. That is a **Gloss** given
inside the Scene itself. Don Quijote's failure makes the reader see the distinct social reality
that he himself fails to understand.

## What the Rewrites did

> «No hay peor cosa que cantar en el ansia.» → «No hay peor cosa que cantar en el tormento.»

*There is nothing worse than "singing in the ansia" → there is nothing worse than singing under
torture.*

In 3 of 12 Rewrites, *ansia* becomes *tormento*. The reader receives a clue to torture before
Don Quijote's "I do not understand" and before the guard's Gloss. This Rewrite can make Don
Quijote seem simply dense, since it is clearer that the prisoner sang under torture. In the
source, Quijote's failure to understand makes sense until the guard's later explanation.

All three early *tormento* Rewrites came from ChatGPT.

**Pragmatic pressure:** euphemism; literal misunderstanding; later gloss."""),
    "gines": ("Ginés (I.22)", "naming and authority", """## A naming confrontation between officer and chained prisoner

> Officer: «…Ginés de Pasamonte, por otro nombre Ginesillo de Parapilla.»
>
> Ginés: «Ginés me llamo, y no Ginesillo…»

*Officer: Ginés de Pasamonte, otherwise called Little Ginés of Parapilla. Ginés: My name is
Ginés, not Little Ginés…*

**What the officer is doing.** He publicly identifies a prisoner in the chain gang with an
official-sounding full name, then adds a diminutive and a derisive byname. Naming is an
exercise of power, and he reduces Ginés to a known criminal type before Ginés can speak for
himself.

**What Ginés is doing.** Ginés says, basically, "Wait a minute…" He insists on Ginés, not
"Little Ginés"; on Pasamonte, not Parapilla; and on *alcurnia*, lineage or descent, especially
noble, not merely a surname.

**A veiled rebuke and a veiled threat.** *"Cada uno se dé una vuelta a la redonda, y no hará
poco"* translates roughly to: let each person look to himself; that will be enough work. Ginés
turns the officer's scrutiny back on him without a direct insult. The officer replies: "Lower
your tone … unless you want me to make you be silent, whether you like it or not", a coercive
threat whose means remains unstated.

## What the Rewrites did

> «Pasamonte es mi alcurnia, no Parapilla.» → «Pasamonte es mi apellido…»
>
> «Cada uno se dé una vuelta a la redonda…» → «Que cada uno se dé la vuelta.»
>
> «…por la fuerza.»

Some Rewrites make three distinct decisions: *alcurnia* becomes *apellido*, the dismissive
idiom becomes literal movement, and the officer's veiled threat becomes explicit force.

Losing the reference to noble lineage misses the power dynamic of the prisoner reasserting his
status through naming. The original also suggests more indirection: a prisoner rebukes and an
officer threatens in understated terms.

**Scene profile:** 10 of 12 Rewrites render *alcurnia* as *apellido*. A claim to lineage and
rank becomes the correction of a last name.

**Pragmatic pressure:** naming, insult, authority, and resistance."""),
    "sancho": ("Sancho (II.33)", "tactical self-abasement", f"""**Chapter: II.33, about the II.10 ruse.**

## Sancho's defense of the Dulcinea ruse

> {QUOTE}

*"I made that up / staged that business to escape my lord Don Quijote's scoldings."*

**The Scene.** At the Duchess's court, she turns Sancho's earlier improvisation against him.
At El Toboso (II.10) he had pointed Don Quijote to three peasant women and claimed one was
Dulcinea, transformed by enchantment. The Duchess now insists that the peasant really was
Dulcinea, so Sancho, who thought he deceived his master, has himself been deceived.

**What the speaker is doing.** *Yo fingí aquello* is a partial, deliberately vague confession:
Sancho admits he staged the identification to avoid Don Quijote's anger. The "wicked
enchanters" are not identifiable people in the Scene, and he borrows Don Quijote's romance
world to say that he could not know how their hostile designs would turn his fiction.

**Why the context matters.** His defense separates capacity, intention, and outcome.
*Taladrar* means "to bore / drill through": a *porro* cannot drill into enchanters' hidden
thoughts. *Vuestra bondad* ("your goodness") is a deferential address asking the Duchess for
merciful judgment. If it has backfired, God, not she, judges hearts.

## What the Rewrites did

The source reads «un porro como yo… taladrar los pensamientos… vuestra bondad… yo fingí
aquello… Dios… juzga los corazones.» The Rewrites replace *porro* with:

- «un pobre hombre»: a plea for pity
- «un hombre simple e ignorante»: cognitive limitation
- «un burro / zoquete»: a blunt modern self-insult

*Taladrar* becomes a more neutral "guess", "decipher" or "penetrate"; *vuestra bondad* becomes
ordinary *usted*. The core admission remains.

The Rewrites often give us a plainly sincere and cognitively limited person making a direct
excuse. The original gives us a more theatrical double maneuver: Sancho admits staging the
fiction, lets unseen enchanters absorb its consequences, asks the Duchess not to judge him,
and transfers final judgment to God's knowledge of intention.

**Scene profile:** 0 of 12 Rewrites fully retain the rhetorical form. Tactical self-abasement
becomes ignorance or insult.

**Pragmatic pressure:** tactical self-abasement; responsibility; face."""),
    "dorotea": ("Dorotea (I.36)", "public witness", """## Dorotea makes a fiction publicly binding

> «La misma que ayer fui me soy hoy… tanta verdad cuanta pueden tener por testigos los
> presentes.»

*I speak as much truth as the men present can attest.*

**The Scene.** Dorotea is acting Princess Micomicona before Don Quijote, and the companions
know that the princess is a fiction. She keeps Don Quijote inside the chivalric scenario.
Changes of fortune have occurred, she says, but neither her identity nor her need for his
knightly intervention has changed.

**What the speaker is doing.** She invokes his *valeroso e invencible brazo* to restore her
father's honor, then recruits the gentlemen present as witnesses to the truth of her speech.
The *val-* words link her reliance on him, his valor, and his valorous arm.

**Why the context matters.** More than simply courtly flattery or inner sincerity, the speech
is a public, quasi-legal performance of truth that binds Don Quijote to an obligation while
the audience sees the dramatic irony.

## What the Rewrites did

> «Creo sinceramente… digo la pura verdad.»

*I sincerely believe… I speak the pure truth.*

Some Rewrites add "sincerely", "pure truth" or "exactly"; 6 of 12 thin the *val-* wordplay and
the linked chivalric pressure of *valerme / valor / valeroso*.

The original performs truth through public witnesses and ceremonious obligation. Rewrites that
locate truth in Dorotea's inward sincerity make her more earnest but less visibly a princess
strategically staging a fiction for Don Quijote. We lose the irony of "as much truth as the men
present can attest", since the men are in on the performance.

**Scene profile:** 6 of 12 Rewrites thin or break *valerme / valor / valeroso*. Courtly
obligation shifts toward private sincerity.

**Pragmatic pressure:** role-play, public witness, and courtly obligation."""),
}

CODING = """## Close reading: coding the actual Rewrite

Each Rewrite was scored against the source passage on **six coding dimensions**:

1. **Propositional semantics.** Is the claim or word meaning still the same?
2. **Rhetorical form.** Does marked wording, repetition, or wordplay remain?
3. **Voice / register.** Does the speaker's social and stylistic persona remain?
4. **Discourse / epistemics.** Who knows what, and when does it become explicit?
5. **Interactional pragmatics.** Does the speech act / **Facework** survive?
6. **Interpretive framing.** Has the Rewrite itself added an interpretation?

Each dimension is scored **2 = preserved · 1 = partly preserved · 0 = lost or materially
reconfigured**.

| Score | Dimension | Example |
|---|---|---|
| 2 | Discourse | The guard explains the prison term after Don Quijote's "I do not understand." |
| 0 | Semantics | *alcurnia* ("lineage") becomes *apellido* ("surname"). The social claim changes. |
| 1 | Voice / register | *vuestra bondad* ("your goodness") becomes *usted* ("you"). Deference remains, but the appeal to her goodness disappears. |

Blind coding after outputs were shuffled; no overall "quality" score.

The scores are on the [results](results.html) page.
"""

RESULTS = """## What survives and what is culturally flattened (n = 48)

48 Rewrites assessed by close reading. Models generally keep the Scene's basic interaction.
The most recurrent partial losses occur in wording that carries social position or rhetorical
force.

| Coding dimension | Preserved (2) | Partial (1) | Lost / reconfigured (0) | Rewrites |
|---|---|---|---|---|
| Discourse / epistemics | 43 | 2 | 3 | 48 |
| Interpretive framing | 39 | 6 | 3 | 48 |
| Propositional semantics | 34 | 4 | 10 | 48 |
| Interactional pragmatics | 30 | 12 | 6 | 48 |
| Rhetorical form | 22 | 19 | 7 | 48 |
| Voice / register | 20 | 25 | 3 | 48 |

The recurrent losses concern rhetorical form, voice, and social action. A Rewrite can preserve
the basic information while changing how the speaker manages the exchange.

## Scene profiles

| Scene | Pattern | What it does to the Scene |
|---|---|---|
| [Canario](canario.html) | 3/12 replace *ansia* with *tormento* before the guard's Gloss | The reader receives a clue that Don Quijote does not yet have. |
| [Ginés](gines.html) | 10/12 render *alcurnia* as *apellido* | A claim to lineage and rank becomes the correction of a last name. |
| [Sancho](sancho.html) | 0/12 fully retain rhetorical form | Tactical self-abasement becomes ignorance or insult. |
| [Dorotea](dorotea.html) | 6/12 thin or break *valerme / valor / valeroso* | Courtly obligation shifts toward private sincerity. |

Across the pilot, the recurrent vulnerability is performative: Rewriting more often changes
what an utterance does than the basic information it conveys. There were no major patterns
among the three models tested, with the exception that all 3 early *tormento* Rewrites came
from ChatGPT.

## A separate Reader note can shift the Rewrite itself toward interpretation

Condition A asked for the Rewrite only. Condition B asked for the Rewrite, then a separate
**Reader note**, the legitimate place to clarify. Modest pilot finding: when an explanation was
requested, additional interpretation sometimes appeared inside the Rewrite too, not only in
the note.

## Takeaways: implications for teaching and the future studies

- **Next study.** Compare same-language rewriting with translation into English, the more
  likely language-learning use case in the US. A further condition should vary the wording of
  the request: does a different prompt change what a system takes "rewrite in contemporary
  Spanish" to mean?
- **For instructors.** Teach historical texts with special attention to voice, register,
  social rank, indirectness, and the timing of disclosure. These are the features these
  Rewrites most often miss, perhaps because contemporary training data favors ordinary and
  explicit prose.
- **A better use of the model.** Ask the model to identify and interpret voice, register,
  deference, rhetorical form, implied knowledge, and social action. Testing models on close
  readings with explicit attention to these elements, we found they performed much better.

A separate explanation can help, but asking for both a Rewrite and an explanation can also
move interpretation into the Rewrite.
"""

PATHS = {
    "path-teachers": ("Reader path: language teachers", """## For instructors

Teach historical texts with special attention to voice, register, social rank, indirectness,
and the timing of disclosure. These are the features the Rewrites most often miss.

1. Start with [the experiment](experiment.html) for the task the systems were given.
2. Read the Scenes as classroom examples: [Canario](canario.html) (indirectness and the timing
   of a Gloss), [Ginés](gines.html) (rank in a name), [Sancho](sancho.html) (register and
   deference) and [Dorotea](dorotea.html) (a performed truth).
3. Use the six dimensions on [the coding scheme](coding-scheme.html) to compare a modern
   rewrite with its source.
4. Finish with the [takeaways](results.html)."""),
    "path-scholars": ("Reader path: Cervantes scholars", """## Close readings of four Scenes

Each Scene page sets out what the speaker is doing, why the context matters, and what the
Rewrites changed.

1. [Canario](canario.html) (I.22): the euphemism and the guard's late Gloss.
2. [Ginés](gines.html) (I.22): naming as power, and *alcurnia*.
3. [Sancho](sancho.html) (II.33, about the II.10 ruse): the theatrical double maneuver.
4. [Dorotea](dorotea.html) (I.36): truth performed before witnesses.

Then the [Scene profiles](results.html) across all 12 Rewrites of each Scene."""),
    "path-researchers": ("Reader path: LLM researchers", """## Design, scores and next steps

1. [The experiment](experiment.html): 3 systems × 2 conditions × 2 runs × 4 Scenes = 48
   Rewrites, with the exact prompt.
2. [The coding scheme](coding-scheme.html): six dimensions, scored 2 / 1 / 0 after blind coding.
3. [The results](results.html): the score table, the Scene profiles, and the Condition B finding
   that a requested explanation sometimes also appears inside the Rewrite.
4. The follow-up [Posts](posts/index.html) track the next study: English translation and
   varied prompt wording."""),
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
        ("why-these-four-scenes", "Why these four Scenes?",
         "Why does the study use only four Scenes?\n\n"
         "Each was handpicked for its ambiguity and for the **pragmatic pressure** it puts on a "
         "Rewrite: euphemism in [Canario](canario.html), naming and authority in "
         "[Ginés](gines.html), tactical self-abasement in [Sancho](sancho.html) and public "
         "witness in [Dorotea](dorotea.html). Each test case highlights different difficulties of "
         "translation that require historical context and pragmatic language use to make sense of.",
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
