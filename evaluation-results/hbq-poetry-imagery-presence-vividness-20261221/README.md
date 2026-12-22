# Poetry imagery miss diagnosis: binary rubric leaves versus graded vividness

This post-hoc, aggregate-only diagnosis asks what the saved six-leaf CWR poetry
image/language score misses on the two exposed on006648 reader-imagery panels:
the [27-poem held-out-item sensory-reader panel](../hbq-poetry-sensory-reader-20261216/README.md)
and the [28-poem imagery expansion](../hbq-poetry-imagery-expansion-20261221/README.md).
It uses only the hash-pinned private prediction and reader-mean files from those
studies. No model or reader judgments were collected, no native receipts were
replayed, and no poem, model response, leaf evidence or individual rating is
disclosed.

## Leaf verdicts are presence and clearance gates

Leaf names abbreviate the shared `form.poetry.general_poetry.` prefix.

| Leaf | sensory_27 YES / NO / N/A | expansion_28 YES / NO / N/A |
| --- | ---: | ---: |
| compression | 27 / 0 / 0 | 28 / 0 / 0 |
| diction | 26 / 1 / 0 | 28 / 0 / 0 |
| figurative | 20 / 0 / 7 | 17 / 0 / 11 |
| image_concrete | 27 / 0 / 0 | 27 / 1 / 0 |
| image_relation | 27 / 0 / 0 | 28 / 0 / 0 |
| no_cliche | 27 / 0 / 0 | 28 / 0 / 0 |

No leaf emitted CANNOT_ASSESS. The six binary states collapse to three saved
verdict patterns on each panel: pattern sizes 1, 7 and 19 on sensory_27, and 1,
10 and 17 on expansion_28. Each panel therefore produces only two distinct
canonical scores: 100 (26 poems) and 84.2105 (one) on sensory_27; 100 (27) and
81.25 (one) on expansion_28. The exact 0-100 ceiling covers 26/27 and 27/28
poems, with zero floor observations. Across both panels there are 55 cases, 53
at the ceiling, four verdict patterns and three canonical scores; that combined
view is descriptive only because the run conditions and dates differ.

Direct vividness (1-7) takes five values on each panel (2-6 on both; 1 and 7
were unused), and the reader means contain 27 distinct values on each panel,
with no reader-mean tie on sensory_27 and one of 378 pairs tied on expansion_28.
The reader reference is not itself saturated.

## Ordering against reader imagery means

Ordering credit is 1 for agreement, 0.5 for a model tie and 0 for opposition on
strict reader-mean pairs; reader ties are excluded. `YES-leaf count` is a simple
presence baseline counting the six saved leaves marked YES; it is not a proposed
score.

| Saved predictor | sensory_27 agree / tie / oppose | Credit | expansion_28 agree / tie / oppose | Credit |
| --- | ---: | ---: | ---: | ---: |
| Canonical six-leaf score | 25 / 325 / 1 | 0.534 | 18 / 350 / 9 | 0.512 |
| Direct vividness | 162 / 104 / 85 | 0.610 | 161 / 104 / 112 | 0.565 |
| Word count | 166 / 47 / 138 | 0.540 | 182 / 44 / 151 | 0.541 |
| YES-leaf count | 37 / 199 / 115 | 0.389 | 83 / 180 / 114 | 0.459 |

Counting satisfied presence leaves is worse than chance against these reader
means: poems marked NOT_APPLICABLE on figurative tend to receive slightly higher
reader imagery ratings, so unweighted presence counting reverses that part of
the ordering. Weighting or re-expressing the six binary gates therefore does not
by itself supply the missing graded quality signal.

## Where the missed ordering sits

| Subset | sensory_27 | expansion_28 |
| --- | ---: | ---: |
| Strict pairs tied by canonical | 325 / 351 | 350 / 377 |
| Direct vividness credit on canonical-tied pairs | 0.594 (142 / 102 / 81) | 0.557 (143 / 104 / 103) |
| Word-count credit on canonical-tied pairs | 0.580 (165 / 47 / 113) | 0.537 (169 / 38 / 143) |
| YES-leaf count credit on canonical-tied pairs | 0.354 (19 / 192 / 114) | 0.443 (65 / 180 / 105) |
| Strict pairs separated by canonical | 26 / 351 | 27 / 377 |
| Direct vividness credit on canonical-separated pairs | 0.808 (20 / 2 / 4) | 0.667 (18 / 0 / 9) |
| Word-count credit on canonical-separated pairs | 0.038 (1 / 0 / 25) | 0.593 (13 / 6 / 8) |

Parentheses give agree / tie / oppose counts. Within the pairs canonical ties,
direct vividness still earns ordering credit 0.594 and 0.557, resolving about
two thirds to three quarters of them into strict predictions aligned with the
reader ordering more often than not. That is the discrimination the binary
gate score cannot express. Word count also exceeds chance on those pairs,
confirming that length is a strong simple baseline; the published direct-minus-
word point estimate is only +0.070 (sensory_27) and +0.024 (expansion_28), and
both bootstrap intervals include zero. On sensory_27 the 26 canonical-separated
pairs all involve the single non-ceiling poem, where word count reverses 25 of
26 reader orderings; that subset is too thin to generalize.

Any function of the saved verdict patterns must tie every strict pair inside one
pattern: 192/351 on sensory_27 and 180/377 on expansion_28. A post-hoc best weak
order over the three patterns reaches 0.670 and 0.565 ordering credit. That is
an optimistic in-sample fit, not a deployable method; on sensory_27 it exploits
categorical NOT_APPLICABLE groups that may track type or block, and on
expansion_28 it matches direct vividness's 0.565 while leaving 180 rather than
104 ties.

## Relation to earlier candidate remedies

Existing reports already tested aggregates and alternate prompts. The
[27-poem confidence projection](../hbq-poetry-sensory-reader-20261216/README.md#post-hoc-confidence-projection)
scored 0.692 versus 0.534 canonical, 0.610 direct and 0.540 word count, but
intervals include zero and self-reported confidence is uncalibrated. The
[28-poem confidence secondary](../hbq-poetry-imagery-expansion-20261221/README.md#confidence-sensitivity)
scored 0.5915 versus 0.512 canonical and 0.565 direct, also with intervals
including zero. The [same-verdict confidence sensitivity](../hbq-poetry-confidence-patterns-expansion-20261221/README.md)
fell from 0.7031 versus 0.5859 direct on the 27-poem panel to 0.6083 versus
0.5778 on the 28-poem panel. The sensory-specificity candidate in the
[27-poem study](../hbq-poetry-sensory-reader-20261216/README.md) scored 0.540
and failed its predeclared screen. None of those remedies produced a robust
graded imagery signal beyond the existing direct vividness prompt.

## Cross-dataset checks

A companion [cross-dataset aggregate](cross-dataset.json) (SHA-256
`69a40a62218db8485d94bf5b2e28c6dab7dd065b84739217e73b4233229760b0`)
re-verifies published ordering credits and arithmetic from six reader panels.
Dashes mark a method not reported for that panel.

| Panel | Cases / strict pairs | Binary CWR | Confidence | Direct vividness | Word count |
| --- | ---: | ---: | ---: | ---: | ---: |
| on006648 imagery 27, English | 27 / 351 | 0.534 | 0.692 | 0.610 | 0.540 |
| on006648 imagery 28 expansion, English | 28 / 377 | 0.512 | 0.592 | 0.565 | 0.541 |
| on006648 imagery earlier 26, all pairs, English | 26 / 324 | 0.483 | 0.603 | 0.481 | - |
| Chaudhuri vividness 25, English | 25 / 299 | 0.455 | 0.542 | 0.742 | 0.711 |
| Porter-Machery imagery 10, English | 10 / 45 | 0.256 | - | 0.367 | 0.467 |
| French poetry imagination 19, French | 19 / 162 | 0.481 | 0.469 | 0.676 | 0.605 |

On the original 12 strictly matched same-type-and-block pairs of the earlier
26-poem study, the published credits were 0.542 canonical, 0.500 confidence
and 0.375 direct, illustrating how strongly subset selection changes the
direct result.

Across the six panels no candidate is uniformly superior. Direct vividness is
higher than binary CWR on 5/6 panels (+0.075, +0.053, +0.288, +0.111 and
+0.194), but is 0.002 below it on the earlier 26-poem all-pairs panel and
trails word count on Porter-Machery (-0.100). Confidence is higher than
canonical on 4/5 panels where both were reported, but is below direct on
Chaudhuri (-0.201) and French (-0.207) and below word count there too. The
binary CWR score is itself below 0.5 on 4/6 panels. Criterion states are mostly
YES on on006648 and Chaudhuri (four of six leaves are constantly YES on both
on006648 panels and one of six on Chaudhuri) and mostly NO on French (diction
and no_cliche are NO on all 19 cases), so coarse binary levels persist in both
directions. Because panels differ in construct, language, exposure and analysis
timing, and the French panel includes nine reader-mean ties, these counts are
descriptive rather than a pooled test. They show that every candidate ordering
credit moves across panels, so a new graded criterion must be tested on fresh
reader-ordered poems rather than inferred from resolution alone.

## Interpretation and next test

The six-leaf projection is a bank of presence and clearance gates, not a
vividness or effectiveness rating. It does not ask how specific, sensorily
vivid or effective the imagery is, and the saved verdicts contain almost no
graded information. Direct vividness is a separate optional prompt rather than
part of that six-leaf rubric, and its lead over the simple word-count baseline
is modest and uncertain. Across other reader-imagery panels its ordering credit
is also mixed (it trails word count on [Porter-Machery](../hbq-porter-machery-poetry-imagery-20261216/README.md)), so it is a comparator
rather than a promotion candidate either. No canonical scoring change follows
from this diagnosis.

A prospective, frozen test on remaining eligible on006648 poems, after
reconciling full exposure history, should compare the existing six-leaf score, a
new graded imagery-quality rubric criterion with explicit anchors separating
presence from vividness and effectiveness, direct vividness and word count.
The primary outcome should be reader-mean ordering credit and tie resolution,
not score spread alone, and a predeclared practical screen should require the
graded criterion to exceed canonical by a meaningful credit margin without
being materially below direct vividness or word count. Shared readers, source
blocks and prior exposure would still limit generalization beyond this source.

[Aggregate](aggregate.json) (SHA-256
`c1b50b212ab8b6eb041ddf562fd5e278ee4f4a6e331ab819e8ba8b9cd154d03a`)
contains aggregate counts, hashes and limits only. Reproduction requires the
retained private prediction and reader-mean files:

```text
python evaluation-results/hbq-poetry-imagery-presence-vividness-20261221/analyze.py --sensory-dir <private-sensory-reader-directory> --expansion-dir <private-expansion-directory> --output <new-aggregate.json>
```

[Cross-dataset aggregate](cross-dataset.json) (SHA-256
`69a40a62218db8485d94bf5b2e28c6dab7dd065b84739217e73b4233229760b0`)
contains the six-panel credits and criterion-state counts and is generated
from public reports only:

```text
python evaluation-results/hbq-poetry-imagery-presence-vividness-20261221/cross_dataset.py --evaluation-root evaluation-results --output <new-cross-dataset.json>
```
