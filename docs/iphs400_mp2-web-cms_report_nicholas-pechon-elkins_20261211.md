# IPHS 400 MP2 report: a small CMS for the TSLL 2026 Sancho Panza study

Nicholas Pechon-Elkins · 2026-12-11 · repo https://github.com/Npelkins/iphs400-mp2-cms · site https://npelkins.github.io/iphs400-mp2-cms/

## 1. What I built, and which grill decisions were mine

I built a local admin console that writes content and is for myself and for presenting/publicizing my TSLL 2026 study presentation of how AI models---represented synecdochically by the contemporary (September 2026) ChatGPT, Claude, and Gemini models---rewrote ambiguous passages when reading a text in a non-English language from hundreds of years ago (Early Modern Spanish), demonstrating either their lack of full reading comprehension or attempts of 'dumbing down' the text to a reader. 

There were 8 tickets (#2--#9), as although the /to-tickets initially yielded a proposal of dividing the work up into 9 tickets, I disagreed with that assessment, and requested a division of work into 8 tickets instead, merged to 8 tickets by folding the proposed Related-pages ticket (T06) into T04. This resulted in 8 tickets against the AI models recommended 9 tickets. In addition, there were 166 tests passed and about 1500 lines of code for the app. 

The roles include the Admin and Editors. The Admin may edit Published content and publish content, while the Editors may write and edit Drafts (that they may create).

I made quite a few decisions during development: that any change to ever-Published content requires a note of that correction at the bottom of that page; that this rule applies to any save, even including a single correction of a typo; that only a PUBLISHED page may replace the current home page, so that no draft page may ever become the home page; that editors may never edit published content, only administrators may; and that the website uses the glosses from my slides rather than the ones created by the model before it had read/consulted the slides.

I made these decisions my own by quite often not accepting the '... (RECOMMENDED)' choices/decisions, but rather either choosing the non-recommended options or writing my own options whenever I deemed the options created by the model insufficient.

One decision for which my answer and the model's recommendation differed occurred when the AI suggested a layout that didn't match the flow of my 17-slide TSLL presentation. The AI model recommended 3 groups (The study / Scenes / Reader paths) to neatly organize the content. Instead, I overrode the AI so this information followed the same order of presentation as were in my slides (set-up, then examples, then scoring, then findings) so separate headings were not needed.

## 2. Where the AI drifted or invented, and what caught it

The AI model drifted when it invented plausible narratives for the English gloss of the Sancho quotation with a "what it asks" column and Reader-path that was not supported by my research slide materials. This includes the Ginés, Dorotea and Canario Scenes, the Sancho gloss, and the "attendee asked" anecdotes and glossed "riñas" as "quarrels" (where my slide had "scoldings"). This was particularly upsetting since it is easy to slip past human reviewers.

These invented narratives were difficult to detect because the AI model writes in convincing and authoritative academic style. My fix was to cut the invented narratives and replace them with real text from my 17 slides. 

However, the spec sub-agent caught the AI error on issue #9. 

Some other errors and suboptimal issues caught with review were:
- (by AI) the admin was unstyled with 404 links detected only with screenshots (not tests).
- the AI claimed it wrote ADR-003 and research terms when it had not (it fixed itself the next iteration)
- the reviewer discovered a security hole in a forged note attached to a never published draft that could've been seen publicly if Published.  


## 3. Skills, prompts and resources, and why those

I used mattpocock skill in this rough order:

- /research
- /grill-with-docs
- /to-spec 
- /to-tickets
- /implement (with tdd then review)
- /code-review (Standards and Spec in parallel)

The grill-with-docs and to-spec steps established my own personal decisions and ensured they were complete and coherent before proceeding to any coding. This minimizes the chance of basic architectural mistakes and major rewrites.

The to-ticket loops decomposed the spec into coherent and tractable tasks that all ran in one session. The reviews used subagents. The Standards and Spec parallel code-review worked together to catch drift.

Per the README.md, the two prompts that mattered most were:
- "accept all eight recommendations but use my human answers where possible ..."
- "iterate over each using AskUserQuestion tool ..."

The WordPress Playground field notes, client brief and my 17-slide presentation for TSLL 2026 were all key resources used to start the project. In addition, the self-guided MP2 manual and scoring rubric guided development to address the key project goals as described in the rubric. As we learned this semester studying mattpocock, he uses CONTEXT.md to define domain specific keyterms (28 terms).

The AI created a script to check the project as it was being developed including:
- (AI created) phase4.sh ticket runner
- (in MP2 repo) usage_report.py to generate usage reports
- (in MP2 repo) check_submission.py to periodic check for compliance with submission requirements.

Next time, I would probably force the AI to prioritize my 17-slide TSLL presentation since that is the ground truth of the research content. This may have prevented the convincing yet wrong fluid academic writing and drift seen when the AI invented content it had not read. Instead, I would push off the coding to a later time when it has a better more accurate set of tickets.

## 4. What I would add next, and what the budget data told me

The current CMS system has a very plain and unattractive UI. This is a known problem we discussed in class, but it is even worse using Sonnet 5.5 models to create the UI and not using specialized UI design skills or tools. If there were more time I would focus on improving the visual UI of the CMS website including standards visual main menu bars and submenus where appropriate.

Token maxxing did not really become a problem. Most of the mattpocock SWE pipeline was completed within a single 5hr window budget for my $20/mo subscription. My official logged ledger figures were 88% of a 5-hour window and 11% of the weekly cap, 120 rows.

By stage: (1) RESEARCH planned for 5% on Haiku low but in fact used 11% on Opus medium (Opus was the top model for the most complex, abstract and critical decisions), (2) GRILL+SPEC+TICKETS: planned for 25% but actual usage was 32% (15% grill, 11% spec, 6% tickets), (3) IMPLEMENTATION: planned for 20% per ticket (7 tickets = 140% for T01-T07) but actual was 12% total for T01-T07 plus 16% alone for T08

The errors in initial estimations were (1) HIGHER due primarily from using Opus instead of the original Haiku for initial planning and key decisions and (2) LOWER due to implementation using Sonnet since the plan was well-laid out and clear.

NOTES:

- My decision for T01-T07 were only 2-4 logged turns each not because I relied on the AI but instead because I had the answers already handwritten.
- Ticket T08 combined work didn't include slides, redeploys, admin links. The ledger's T08 label stayed so later work was logged under it. The context window reached 89% before auto compaction. The logged T08 ticket was large that may be explored in the future for breaking into several smaller tickets.
- The reviews made on medium instead of on high and instead of being reviewed afterwards reviews were made within each ticket session. Thus, there is no breakout costs for review.

The biggest decision regret was creating a conflict between my own slide header (II.10) and my grill answer 24 (II.33). Specifically, I chose II.10 but later changed my mind that later had to be clarified. The second best practice I would change is not letting the context window exceed 30-40% before compaction (for T08 it got up to 89%).

