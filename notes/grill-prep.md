# Grill prep

Questions the `/grill-with-docs` session is likely to ask, drafted from
`notes/client-brief.md`, `notes/cms-field-notes.md` and the TSLL 2026 slides
(`dev/slides_tsll2026_v2_What_AI_Makes_of_Sancho_Panza.pdf`).

**How to use this file.** Answer each question in your own words, in the `>`
line under it. Rubric A1 samples 10 of your grill answers and counts the ones
that add a fact about *your* project, or override the recommended answer with a
reason. So a strong answer names something concrete: a scene, a person, a
date, a number from the slides. "Yes, sounds good" scores nothing. Bring these
answers into the grill session and adapt them to the exact question asked.

Skip any question you don't care about. The grill stops when you can answer the
five questions in section F without hedging.

---

## A. Who uses the admin console (roles: rubric capability 2)

1. Who is the assistant who drafts? A real person (name or role), or hypothetical?
   > Hypothetical: no one yet; the editor role is for a future helper. *(picked)*
2. What may the assistant (editor role) do that you (admin) would never want
   to do yourself, and what must they never be able to do? (Publish? Delete a
   scene page? Edit the results numbers? Create users?)
   > Never publish, never delete pages, never manage users. Also never edit published content (see 29). *(picked)*
3. When the assistant finishes a draft, how do you find out it is ready for
   you to review?
   > Drafts awaiting review show on the admin dashboard. *(picked)*
4. Should anyone besides you ever hold the admin role?
   > Only me. Exactly one admin. *(picked)*

## B. Pages: the permanent content (capability 4)

5. Which pages should the public navigation show, and in what order? The slides
   suggest: the experiment, the four scenes (Canario, Ginés, Sancho, Dorotea),
   the coding scheme, the results/synthesis, the takeaways. What would you add,
   merge or drop?
   > The experiment, the four scenes, the coding scheme, results + takeaways. *(picked)*
6. Is each of the four scenes its own page, or one "Scenes" page? Why?
   > One page per scene (four pages). *(picked)*
7. A reader arriving from the conference wants one thing first. What is it:
   the main finding (performative force gets flattened), a specific scene, or
   the method?
   > The main finding: rewrites keep the information but flatten what the speech does. *(picked)*
8. Should a page show who wrote it and when it was last updated, or is that
   only for posts?
   > Last-updated date only, no author. *(picked)*

## C. Posts: the dated content (capability 3)

9. Your brief says posts could cover questions, follow-ups and discussions.
   Give two or three real post titles you could imagine writing in the first
   month after TSLL 2026.
   > Q&A from the talk. *(picked)*
10. The slides name a next study (English translation, and varied prompt
    wording). Do results from that become new posts, new pages, or updates to
    existing pages?
    > Posts; the pilot pages stay as they are. *(picked)*
11. Readers who asked questions at the talk: do their questions appear by
    name, anonymised, or not at all?
    > Anonymised ("an attendee asked…"). *(picked)*

## D. Publishing and corrections (capabilities 3, 7)

12. "Findings should not be alterable." Once a results page is published, who
    may change it, and what should happen if you find an error (for example
    the slide 10 chapter reference, see section G)? Silent fix, visible
    correction note, or a new post?
    > Admin fixes the page and adds a visible, dated correction note. *(picked)*
13. Do you need to unpublish something (return it to draft), or only publish
    forward?
    > Unpublish allowed: admin returns it to draft; the next export removes it. *(picked)*
14. Slugs: should scene pages use the chapter reference (`i-22-canario`), the
    character (`canario`), or something else? Will the assistant ever need to
    change a slug after publishing?
    > Character slugs (canario, gines, sancho, dorotea), locked once published. *(picked)*

## E. Content details your site must handle (capability 5, sanitizing)

15. The source quotes use «guillemets», accents (Ginés, fingí) and
    early-modern spellings. Have you seen any tool mangle these before? What
    would count as a rendering failure for you?
    > Lost accents, lost «guillemets», and any automatic 'fixing' of early-modern spelling all count as failures. *(picked)*
16. Each scene has a source quote, an English gloss, and commentary. Should
    the editor give those three parts any structure, or is free Markdown
    enough?
    > Free Markdown (blockquote for source, italics for gloss), not separate fields. *(picked)*
17. The results slide is a stacked bar chart (preserved / partial / lost for 6
    dimensions, n = 48). On the site: an image, a Markdown table, or both?
    > Markdown table. *(picked)*

## F. Stop conditions: answer these without hedging

18. What is a **post** on this site?
    > A dated follow-up to the talk: an anonymised attendee question and my answer, or results from the next study. Never in the navigation. *(picked)*
19. What is a **page** on this site?
    > Permanent content about the pilot study (the experiment, one page per scene, the coding scheme, results), shown in the navigation with a last-updated date. *(picked)*
20. **Who may do what?** (admin vs editor, in one or two sentences)
    > I am the only admin: I publish, unpublish, edit published content, delete and manage users. An editor writes and edits drafts only. *(picked)*
21. What does **publishing** mean here?
    > The admin marks a draft published; the next `cms publish` writes it to the static site on GitHub Pages. Unpublishing removes it at the next export. *(picked)*
22. What is explicitly **out of scope**? (Comments? Reader accounts? Search?
    Uploading the 48 rewrites as data? Bilingual Spanish/English UI?)
    > Search, reader comments, reader accounts, and the 48-rewrite dataset. *(picked)*

## G. Facts to confirm before they reach the site (found in the slides)

These are not grill questions. They are inconsistencies I noticed, and the
answers decide what goes into `CONTEXT.md` and the published pages.

23. Name spelling: the slides say **Nicolas** Pechon-Elkins; the client brief
    says **Nicholas**. Which is right?
    > Nicholas (fix the slides). *(picked)*
24. Slide 10's header says Sancho's passage is **II.10**, but its footer says
    **II.33**. The Duchess scene with «Yo fingí aquello» is in II.33; II.10 is
    the El Toboso scene it refers back to. Which reference should the site use?
    > Both: "II.33, about the II.10 ruse". *(picked)*
25. Slides 8–9 spell the name both **Pasamonte** (in the Spanish) and
    **Passamonte** (in the English glosses). Keep both, or standardise?
    > Pasamonte everywhere. *(picked)*
26. The three AI systems are unnamed except for ChatGPT on slide 16. Will the
    site name all three (and their versions and run dates)?
    > Name all three, with run dates; versions only once confirmed (see 30). *(picked, revised in 30)*
27. "AI CoLab Fellow": should the site say where (Kenyon?) and link to it?
    > Name only: "AI CoLab Fellow, Kenyon College", no link (see 30). *(revised in 30)*

## H. Your terms for the glossary (rubric S1.2: at least 8 client-domain terms)

The grill writes `CONTEXT.md` as terms settle. These candidates come from your
slides. Mark each **keep**, **rename** (to what), or **drop**, so the glossary
uses your words, not mine:

| Candidate term | From | Keep / rename / drop |
|---|---|---|
| scene (or passage?) | slides 4, 6–13 | keep |
| rewrite | slide 2 | keep |
| reader note | slides 2, 14 | keep |
| condition A / condition B | slide 14 | keep |
| coding dimension (the six) | slide 5 | keep |
| preserved / partial / lost (2 / 1 / 0) | slide 5 | keep |
| pragmatic pressure | slide 4 | keep |
| register | slides 3, 5 | keep |
| facework | slides 3, 5 | keep |
| gloss | slides 4, 6 | keep |
| corpus (the 48 rewrites) | slide 2 | keep |
| passage profile | slide 16 | keep |
| flattening | slide 15 | keep |

---

## Questions that came up during batch work

(Added as automated steps run. Answer when convenient.)

28. (From `notes/cms-research.md`.) WordPress keeps slugs unique per type, so a
    post and a page could share a slug. Should a post and a page ever be allowed
    the same slug on your site, e.g. a "canario" page and a "canario" post?
    > No: slugs unique site-wide. *(picked)*
29. (From `notes/cms-research.md`.) WordPress and Drupal keep revisions of every
    saved change; static generators leave that to git. Your brief asks for an
    audit trail on findings. Is a revision history in scope, or is "only the
    admin can edit published findings" enough?
    > No revision history: only the admin edits published content, plus visible correction notes. *(picked)*

30. (From answering 26–27.) Names, versions and run dates of the three AI systems
    (slide 16 names only ChatGPT), and the institution and URL of the AI CoLab
    fellowship.
    > ChatGPT, Claude and Gemini, paid tiers, run 1–21 September 2026 (before Opus 5.5, Sonnet 5.5
    > and Gemini 4 Argon). The site says "ChatGPT, Claude and Gemini (paid consumer apps,
    > September 2026)" with no version numbers, since the exact versions aren't confirmed.
    > Likely candidates from a web search on 2026-12-11, unconfirmed: ChatGPT GPT-5.5/5.6 family;
    > Claude Opus 5, Sonnet 5 or Fable 5; Gemini 3.x (3.8 Flash dated Sep 2).
    > Fellowship: AI CoLab Fellow, Kenyon College, no link. *(answered in chat)*

**Section F (18–21)** was picked from drafts built on answers 1–17 and 22. These
are the grill's stop questions, so say them in your own words in the session.
