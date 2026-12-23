# Poetry imagery confidence projection: tie resolution versus calibration

**Correction, 23 December 2026.** Use [aggregate v2](aggregate-v2.json).
The [original aggregate](aggregate.json) bootstrapped absolute mapped
scores rather than absolute errors relative to reader means. Its direct
and midpoint intervals are superseded. The point estimates, ranking
results and canonical comparison intervals are unchanged. A separate
calculation resampling on the 1–7 scale reproduced all 12 corrected
endpoints before rounding.

This post-hoc analysis asks whether the six-leaf confidence projection improves
reader-mean ordering credit over the canonical score by resolving canonical
ties, correcting canonical strict-order errors, or changing absolute
calibration. It reuses the saved six-leaf verdicts, self-reported confidences,
direct vividness scores, word counts and reader means from the exposed
[27-poem on006648 sensory-reader study](../hbq-poetry-sensory-reader-20261216/README.md)
and the exposed
[28-poem on006648 imagery expansion](../hbq-poetry-imagery-expansion-20261221/README.md).
No new model judgment or human rating was collected.

The canonical domain score is the assessed leaf weight carrying YES divided by
all assessed YES/NO leaf weight; confidence does not enter the canonical score.
Here the candidate confidence projection weights each assessed YES leaf by its
reported confidence and each NO leaf by one minus confidence, using the saved
leaf weight; `NOT_APPLICABLE` and `CANNOT_ASSESS` leaves are excluded. Ordering
credit awards 1 for agreement with the reader-mean direction, 0.5 for a model
tie and 0 for opposition; reader ties are excluded.

## Rank ordering

The 27-poem panel has 351 strict reader-mean pairs and no reader ties; the
28-poem panel has 377 strict pairs and one reader tie.

| Panel | Method | Agree / tie / oppose | Ordering credit |
| --- | --- | ---: | ---: |
| 27 poems | Canonical six-leaf score | 25 / 325 / 1 | 0.5342 |
| 27 poems | Six-leaf confidence projection | 242 / 2 / 107 | **0.6923** |
| 27 poems | Canonical, confidence tie-break | 242 / 2 / 107 | **0.6923** |
| 27 poems | Same-verdict-only confidence tie-break | 141 / 135 / 75 | 0.5940 |
| 27 poems | Direct vividness | 162 / 104 / 85 | 0.6097 |
| 27 poems | Word count | 166 / 47 / 138 | 0.5399 |
| 28 poems | Canonical six-leaf score | 18 / 350 / 9 | 0.5119 |
| 28 poems | Six-leaf confidence projection | 223 / 0 / 154 | **0.5915** |
| 28 poems | Canonical, confidence tie-break | 223 / 0 / 154 | **0.5915** |
| 28 poems | Same-verdict-only confidence tie-break | 124 / 170 / 83 | 0.5544 |
| 28 poems | Direct vividness | 161 / 104 / 112 | 0.5650 |
| 28 poems | Word count | 182 / 44 / 151 | 0.5411 |

## Scoring-step decomposition

The confidence projection preserves the canonical direction on all 26
canonical-separated pairs in the 27-poem panel and all 27 in the 28-poem panel.
It therefore inherits the canonical errors on those pairs (1/26 and 9/27) rather
than correcting them. Consequently, replacing only canonical ties with the
confidence ordering produces the same pair directions as using confidence on
all pairs, and all of the observed ordering-credit gain comes from
canonical-tied pairs.

| Panel | Canonical credit | Confidence credit | Total gain | Gain from canonical ties | Gain from separated pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 27 poems | 0.5342 | 0.6923 | +0.1581 | +0.1581 | 0.0000 |
| 28 poems | 0.5119 | 0.5915 | +0.0796 | +0.0796 | 0.0000 |

Within canonical-tied pairs, the confidence projection earned 0.6708 (27
poems) and 0.5857 (28 poems) ordering credit, versus 0.5938 and 0.5571 for
direct vividness and 0.5800 and 0.5371 for word count. Applying the confidence
tie-break only when the six-leaf verdict pattern is identical gave 0.5940 and
0.5544 across the full panels, below direct vividness (0.6097 and 0.5650).
Inside the strict same-verdict subset itself (192 and 180 pairs), confidence
credit was 0.6094 and 0.5889 versus 0.5859 and 0.5778 for direct vividness;
the same-verdict restriction leaves many cross-verdict canonical ties
unresolved.

## Calibration

Mapping canonical scores by dividing by 100, direct vividness and reader means
by `(score - 1) / 6`, and keeping confidence unchanged gives the following
poem-level absolute errors:

| Method | 27-poem mapped MAE | 28-poem mapped MAE |
| --- | ---: | ---: |
| Canonical six-leaf score | 0.3062 | 0.3321 |
| Six-leaf confidence projection | 0.2366 | 0.2655 |
| Direct vividness | 0.1271 | 0.1476 |
| Constant midpoint 0.5 | 0.1880 | 0.1729 |

A paired 4,000-draw poem bootstrap holding observed reader means and the case
set fixed gives conditional 95% intervals for the confidence-minus-canonical
MAE difference of `[-0.0794, -0.0595]` on the 27-poem panel and
`[-0.0748, -0.0586]` on the 28-poem panel. The corresponding confidence-minus-
direct intervals are `[+0.0665, +0.1481]` and `[+0.0548, +0.1739]`, and
confidence-minus-midpoint intervals are `[−0.0009, +0.1007]` and
`[+0.0371, +0.1535]`. Confidence is closer to the mapped reader means
than canonical but farther than direct vividness. The midpoint has lower
point error on both panels; the first interval includes zero.

## Interpretation and decision

Ranking and calibration answer different questions. The confidence projection
improves reader-mean ordering credit over the canonical score on both exposed
panels, but it does so by ordering canonical ties while retaining every strict
canonical ordering error. Its absolute mapped error improves on canonical but
is much worse than direct vividness and the constant midpoint. Self-reported
confidence is therefore a ranking signal, not a calibrated quality estimate.

These are post-hoc analyses of two already exposed panels from the same source
and likely the same reader pool, with shared readers and poems across pairs.
The tie-break equivalence is observed on these two development panels and does
not establish a general scoring rule. No scoring change, default change or
promotion follows; prospective frozen evaluation on an independent suitable
cohort would be required first.

[Corrected aggregate](aggregate-v2.json) (SHA-256
`624c55c16454ac7ae684369fcee134c9aea4df35e984e8084447bd8a4c9ec24b`) contains
aggregate counts, hashes, interval estimates and limitations only. Reproduction
requires the retained private prediction freeze, reader means and native-score
outputs, which are not published:

```text
python evaluation-results/hbq-poetry-confidence-scoring-step-20261221/analyze.py --sensory-dir <private-sensory-reader-directory> --sensory-live <private-sensory-live-v1-directory> --expansion-dir <private-expansion-directory> --expansion-live <private-expansion-live-v1-directory> --output <new-aggregate.json>
```
