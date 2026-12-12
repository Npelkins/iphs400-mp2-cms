# TSLL 2026 research site

A small CMS for the site presenting Nicholas Pechon-Elkins's TSLL 2026 study of how
LLMs read ambiguous early modern Spanish scenes in *Don Quixote*. The site lets
conference readers move through the study by interest, not in slide order.

## Content

**Page**:
Permanent content about the pilot study (the experiment, one page per **Scene**, the
coding scheme, results), shown in the navigation with a last-updated date and no author.
_Avoid_: article, section

**Post**:
A dated follow-up to the talk: an anonymised attendee question and the answer, or
results from the next study. Shows its author and date; never in the navigation.
_Avoid_: blog entry, update, news

**Scene**:
One of the four short episodes from *Don Quixote* handpicked for their ambiguity
(Canario I.22, Ginés I.22, Sancho II.33, Dorotea I.36); each has its own **Page**.
_Avoid_: passage, test case, excerpt, example

**Reader path**:
A **Page** that lays out a route through the **Scenes** and findings for one kind of
reader, such as language teachers, Cervantes scholars, or LLM researchers.
_Avoid_: track, journey, tour

**Related page**:
The one **Page** a **Post** follows up on; that **Page** lists its **Posts**.
_Avoid_: parent, category, tag

**Nav order**:
The number that places a **Page** in the site navigation (lowest first, title breaks
ties). Only **Pages** have one.
_Avoid_: weight, position

**Home page**:
The one **Page** written to `index.html` and left out of the navigation; the site
title links to it. Marking another **Page** as home replaces it.
_Avoid_: front page, landing page

**Correction**:
A dated public note recording a change to content that was ever **Published**,
whether edited while **Published** or changed and then republished.
_Avoid_: errata, revision, changelog

## Status and people

**Draft**:
Content that only the admin console can see, including **Unpublished** content;
every **Draft** is awaiting the **Admin**'s review.
_Avoid_: pending, submitted, in review

**Published**:
Content the **Admin** has approved for the public site.
_Avoid_: live, released, approved

**Publish**:
The **Admin** marks a **Draft** published; the next `cms publish` writes it to the
static site on GitHub Pages. Publishing is the only approval step.
_Avoid_: release, approve, submit, export, deploy

**Unpublish**:
The **Admin** returns **Published** content to **Draft**; the next `cms publish`
removes it from the site.
_Avoid_: withdraw, retract, archive

**Admin**:
The site owner, Nicholas, and the only person with this role: publishes, unpublishes,
edits **Published** content, deletes, and manages users. There is always exactly one;
making an **Editor** the **Admin** hands the role over.
_Avoid_: owner, superuser

**Editor**:
A drafting helper, not yet appointed: writes and edits **Drafts** that were never
**Published**, and may delete only their own.
_Avoid_: assistant, author, contributor

## The study

**Rewrite**:
An AI system's contemporary-Spanish version of a **Scene**'s early modern Spanish
source, asked to keep its turns of speech and content.
_Avoid_: modernization, output, paraphrase

**Corpus**:
The pilot's 48 **Rewrites**: 3 AI systems × 2 **Conditions** × 2 runs × 4 **Scenes**.
_Avoid_: dataset, sample

**Condition**:
One of the two prompt formats: Condition A asks for the **Rewrite** only; Condition B
asks for a **Rewrite** plus a **Reader note**.
_Avoid_: format, variant, prompt type

**Reader note**:
The separate explanation requested in Condition B, the legitimate place for an AI
system to clarify a **Scene** outside the **Rewrite**.
_Avoid_: commentary, annotation, explanation

**Pragmatic pressure**:
The particular difficulty a **Scene** was chosen for, such as euphemism (Canario),
naming and authority (Ginés), tactical self-abasement (Sancho), or public witness
(Dorotea).
_Avoid_: challenge, difficulty

**Coding dimension**:
One of the six aspects each **Rewrite** is scored on against its source: propositional
semantics, rhetorical form, voice / register, discourse / epistemics, interactional
pragmatics, and interpretive framing.
_Avoid_: criterion, category, metric

**Preserved / Partial / Lost**:
The score a **Rewrite** receives on one **Coding dimension**: 2 preserved, 1 partly
preserved, 0 lost or materially reconfigured. There is no overall quality score.
_Avoid_: pass / fail, correct / wrong

**Register**:
The social and stylistic level of a speaker's language, which signals rank and a
character's own voice.
_Avoid_: tone, style, formality

**Facework**:
What a speaker does to claim, protect, or yield social standing, such as deference or
self-abasement.
_Avoid_: politeness, manners

**Gloss**:
An explanation given inside the **Scene** itself, such as the guard explaining that
*cantar en el ansia* means confessing under torture.
_Avoid_: explanation, clarification

**Translation**:
Either the English rendering shown beneath a Spanish source line on the site, or an
AI system's English version of a **Scene** in the next study; context tells them apart.
_Avoid_: gloss, English version

**Scene profile**:
The pattern across one **Scene**'s 12 **Rewrites**, such as 10/12 rendering
*alcurnia* as *apellido* in Ginés.
_Avoid_: passage profile, scene summary

**Flattening**:
The study's main finding: a **Rewrite** keeps the basic information but loses what
the utterance does, its rhetorical force, **Register**, or social action.
_Avoid_: loss, simplification, error
