# Graded imagery on 41 reserved poems

The [graded criterion](criterion.txt) passed its prospective screen. On
40 poems with reader means, it improved ordering credit over the six-question
CWR image/language score by **12.39 percentage points** [2.56, 20.09].
It finished just half a credit point ahead of direct vividness across 779
pairs. Direct vividness estimated the rating level more accurately. Keep
the graded criterion for further testing; this does not justify a default
change or establish a reliable advantage over direct judgment or length.

| Method | Correct / tied / reversed | Credit [95% range] | Graded minus method [95% range] | Exact / near ceiling | Mapped MAE |
|---|---:|---:|---:|---:|---:|
| Graded imagery (0–4) | 350 / 304 / 125 | .6444 [.527, .729] | — | 10 / 10 | .1883 |
| CWR six questions (0–100) | 73 / 665 / 41 | .5205 [.460, .582] | +.1239 [.026, .201] | 37 / 37 | .3075 |
| Direct vividness (1–7) | 395 / 213 / 171 | .6438 [.536, .728] | +.0006 [−.096, .080] | 0 / 0 | .1285 |
| Whitespace word count | 455 / 86 / 238 | .6393 [.500, .750] | +.0051 [−.147, .155] | — | — |
| CWR confidence projection (0–1, secondary) | 482 / 3 / 294 | .6207 [.499, .726] | +.0237 [−.083, .116] | 0 / 35 | .2464 |

All four bounded methods had zero exact or near floors. Near means
within 10% of the range, inclusive; counts use the same 40 poems.
Mean absolute error linearly maps both predictions and the reader means
to 0–1. This assumes equal spacing, a sensitivity check for ordinal grades.

## Which distinctions mattered?

On 665 pairs tied by CWR, the graded question recovered 286 correct
orders but introduced 93 reversals; 286 stayed tied. On 480 pairs
with identical six-question verdicts it earned .646, direct .652 and
word count .711. On the 140 pairs also tied by direct, the graded
question earned .564 and word count .754. A score can recover
information lost in aggregation without isolating imagery from length.

The 40 grades were 0, 8, 0, 22 and 10 at levels 0 through 4. The judge
never used level 2 (vivid but inert), so **vividness and active
contribution yielded identical binary decisions**. This panel cannot
tell whether the judge reliably distinguishes those constructs.

| Fixed binary cutoff | Credit | Correct orders lost | Reversals avoided |
|---|---:|---:|---:|
| ≥1 presence | .5000 | 350 | 125 |
| ≥2 vivid | .5976 | 146 | 73 |
| ≥3 active | .5976 | 146 | 73 |
| ≥4 transformative | .5866 | 133 | 43 |

The full grade's advantage over the vivid cutoff was +.0469
[−.0264, .1079]. Among 495 strict pairs where both grades were at least
2, full grades earned .574 versus direct .597 and length .667. Reader
imagery ratings are not a direct measure of literary effectiveness.

## Design and limits

The frozen selection took all 41 remaining identity-qualified H/S poems
from on006648 after excluding prior selections, controls and three source
variants. The [earlier 27 and 28 poems](../hbq-poetry-confidence-reader-expansion-20261223/README.md)
informed the design. Prior metadata checks found no known model use of
these 41 texts but cannot rule out unrecorded or training exposure.
This is a prospective within-source test with a shared reader pool,
not independent replication.

One tools-off GPT-6.1 Sol high reading per poem per method yielded
123 locally verified receipts, with 41 numeric scores per method.
The weighted six-question bank came first, then graded imagery and
direct vividness, each in a separate session. The confidence projection
reuses the bank. Same-method repeats, order effects and inter-judge
reliability are unavailable. Local receipt checks do not authenticate
the backend. Predictions were frozen before projecting the selected
existing behavioral ratings (ds006648 1.0.0).

Of 2,091 reader–poem slots, 1,973 joined and 118 did not. One poem
had no joined ratings, leaving 47–51 ratings per included poem. Nothing
was imputed or replaced. One of 780 pairs tied on reader means and was
excluded. Correct orders earn 1, model ties ½, reversals 0. Ranges are
paired percentile summaries from 4,000 joint poem and reader bootstrap
draws (seed 20261217), not intervals treating pairs as independent.
The preset screen required ≥20 poems, ≥100 strict pairs, ≥.05 gain over
CWR, no deficit to either direct or words and fewer ties than CWR. It did
not require statistical superiority. The four cuts were frozen secondary
checks and cannot change the screen.

[Primary counts](primary.json) · [Secondary matrices](resolution.json).
Run `python -B recount.py` in this directory to verify credits, the screen
and all four cutoff results from public counts. A separate private
calculation from individual ratings verified all primary order partitions
and mapped errors. The public counts cannot reproduce reader joins,
bootstrap draws or native execution. Text, responses and ratings stay private.
