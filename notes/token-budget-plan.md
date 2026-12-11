# Token budget plan

Manual 5.4. Committed before the first `/implement` commit (rubric B7a).
Models: `/model` offers Opus 5.5, Sonnet 5.5 and Haiku 5.5 on this account (no `opusplan`).

| Stage | Model | Effort | Your estimate (% of a 5-hour window) |
|---|---|---|---|
| `/research`, quick lookups | Haiku 5.5 | low | 5% |
| `/grill-with-docs`, `/to-spec`, `/to-tickets` | Opus 5.5 | high | 25% |
| `/implement` + `/tdd` (per ticket) | Sonnet 5.5 | medium | 15% |
| `/code-review` (per ticket) | Sonnet 5.5 | high | 5% |

## How many 5-hour windows will the 9 tickets take?
3 windows. The estimates add up to 5% + 25% + 9 × (15% + 5%) = 210% of a window, about 2.1. I rounded up to leave slack for first estimates running low.

## How much of one week is that?
About 40% of the weekly cap. In my ledger, exB used 5% of the 5-hour window and 1% weekly, a 5:1 ratio, so 210% ÷ 5 ≈ 42%.

## Which stage will you cut first if you are wrong?
Code-review effort: run `/code-review` on Sonnet 5.5 at medium instead of high.
