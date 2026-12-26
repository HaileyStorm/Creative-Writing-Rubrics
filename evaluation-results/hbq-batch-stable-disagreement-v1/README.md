# Stable disagreement across batch sizes

This is a post-hoc recount of the public [five-repeat, one-story batching study](../the-part-that-arrives-first-repeatability/). It compares the same 178 criterion IDs in its 24-leaf and single-batch arms. It uses saved historical GPT-5.6 Sol judgments, not new model calls or a human reference.

Of the 178 criteria, 143 returned the same state in all five runs **within each arm**. In 142 the two arms had the same state; one was stable but different across arms: `core.voice_and_stylistic_identity.project_fidelity` was `NOT_APPLICABLE` in all five 24-leaf runs and `CANNOT_ASSESS` in all five single-batch runs. Five criteria had different modal states across arms, including that one.

The original run notes in both arms say that no established project voice or comparison was supplied. The two labels have different scoring semantics: the current scorer removes `NOT_APPLICABLE` from the applicable weight and retains `CANNOT_ASSESS` as unassessed weight. This is a concrete example of stable judgments leaving an applicability decision unresolved; it does not by itself identify the correct historical label or establish its historical score effect. The criterion's current text is conditional on an established voice being supplied, but this recount does not prove identical historical prompt instructions or that batch size alone caused the difference.

## What moved the observed score?

The 24-leaf runs averaged **89.599** versus **87.775** for one batch.
The smaller batches scored higher in 20 of 25 cross-run comparisons.
But the mean absolute difference between two readings *at the same size*
was 2.504 points for 24 leaves and 1.978 for one batch (ten pairs each).
Either exceeds the 1.824-point difference in means. A single comparison
could easily give a different impression of the size or direction.

| Source of difference, 24 leaves minus single | Mean points | Range dropping one run from each arm |
|---|---:|---:|
| YES versus NO | +1.564 | +0.467 to +2.939 |
| Assessed versus excluded from observed score | +0.260 | +0.203 to +0.365 |
| Total | +1.824 | +0.714 to +3.168 |

About 86% of the net gap came from opposite answers to questions both
readings assessed. Resolving applicability alone would miss most of the
disagreement. Smaller deductions for repetition contributed +0.601 points,
the freshness domain +0.478 and holistic success +0.400; emotional and
intellectual effect offset them by 0.324. Individual changes also cancel:
the purple-prose fatigue question contributed +0.500, but the whole
purple-prose penalty contributed only +0.167. A useful follow-up would
hold presentation fixed and compare what the judge cited as redundant
versus purposeful repetition. These data cannot tell which reading is better.

Run `python evaluation-results/hbq-batch-stable-disagreement-v1/attribution.py`
from the repository root. For each scored domain or penalty, let A be assessed
weight, F failed weight and r = F/A. With all 100 base points assessed at
the domain level and no clipping, the score is 100 minus the sum of each
domain or penalty cap times r. For each pair, allocate the change in r
as (change in F minus mean r times change in A) divided by mean A,
using each question's changes and the two endpoint means. This symmetric
accounting identity reconciles each pair before rounding. Both unassessed
states have zero assessed and failed weight. Supplemental answers carry
no points. The script checks reconstruction against all ten saved scores.
The ranges recompute means for every 4-by-4 subset, not confidence intervals.
The allocation describes these reports, not causal effects of changing
individual questions or independent replication across stories.

## Scoring sensitivity

A separate current-scorer replay reproduced the saved final-score bounds, weighted coverage, status and hard-gate status for all ten runs. Changing only this criterion from its saved state to the other state left the observed score and `SCORED` status unchanged in all ten hypothetical replays. For the 24-leaf runs, replacing `NOT_APPLICABLE` with `CANNOT_ASSESS` lowered reported coverage by 0.0096 and the lower score bound by approximately 0.955 points. For the single-batch runs, the reverse change raised coverage by 0.0095–0.0096 and the lower bound by 0.895–0.955 points. Upper bounds remained unchanged in nine runs and fell by 0.0606 in one. These are differences in rounded report values; bounds are not confidence intervals.

The [replay script](impact.py) checks the saved headline values before the hypothetical change and records its source and input hashes in [impact.json](impact.json). To reproduce from this checkout, run `python evaluation-results/hbq-batch-stable-disagreement-v1/impact.py . impact.json`. This is a counterfactual on existing public judgments, not a newly admitted judgment, a historical executable attestation, or evidence that either label is correct. Other input fields and judgments remain unchanged.

The originally paired repetition numbers agree on 824 of 890 criterion-pairs (92.58%). Comparing each of the five runs in one arm with all five in the other yields 4,110 agreements in 4,450 criterion-pairs (92.36%). The latter reuses the same ten runs 25 times per criterion: it is a descriptive pairing sensitivity, not 4,450 independent observations or a confidence interval. The one story, five runs, and post-result selection do not establish population repeatability, literary correctness, human alignment, or a general preference for either batch size.

To regenerate from this checkout:

```sh
python evaluation-results/hbq-batch-stable-disagreement-v1/analyze.py \
  evaluation-results/the-part-that-arrives-first-repeatability/results result.json
```

The script validates matching question membership and checks the published leaf summary against each original verdict file before counting. The output records the SHA-256 of every input. It reads public verdicts and emits aggregate counts plus the already-public example ID; it does not authenticate the original runtime or alter historical scores.
