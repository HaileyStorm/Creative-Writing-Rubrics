# CWR did not improve direct playability as a tie-break

On 105 of 120 planned LudicMetrics backstories, using the nine-question CWR character-sheet score to break ties in the direct playability rating reduced agreement with expert orderings. Credit fell from **0.676 to 0.662** overall and from **0.555 to 0.516** among pairs from the same generator. The rule failed all three criteria of the fixed retrospective screen.

This analysis reuses the [three-cohort study](../ludic-three-cohort-playability-20261217/README.md), including 33/36, 29/36 and 43/48 cases from its three selections. Each matched case has a CWR score, a direct 1–7 playability rating, the source author's playability index (LPI), a word count and a mean from at least three expert ratings. The 15 nonmatching cases stay excluded. Each method uses the same cases and each tie-break preserves every strict direct order: only equal direct scores are ordered by higher CWR, LPI or word count. Correct predictions earn one credit, ties earn half and incorrect orders earn zero; pairs with equal expert means are excluded.

| Scope | Strict expert pairs | Expert ties excluded | Direct ties | Direct | Then CWR | Then LPI | Then words |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All generators, all cohorts | 5,170 | 290 | 1,430 | .6758 | .6622 | .6810 | .6968 |
| Same generator, all cohorts | 994 | 71 | 505 | .5548 | .5156 | .5508 | .5694 |
| Different generators | 4,176 | 219 | 925 | .7046 | .6971 | .7120 | .7271 |
| Same generator, first cohort | 107 | 10 | 49 | .5561 | .4673 | .5374 | .5514 |
| Same generator, second cohort | 80 | 7 | 53 | .5813 | .4563 | .7000 | .6125 |
| Same generator, third cohort | 168 | 12 | 91 | .5208 | .5476 | .5119 | .5655 |

| Tie-break | All 1,430 direct ties: correct / tied / incorrect | Same-generator 505 direct ties: correct / tied / incorrect |
| --- | ---: | ---: |
| CWR | 371 / 547 / 512 | 117 / 193 / 195 |
| Source LPI | 687 / 110 / 633 | 223 / 51 / 231 |
| Word count | 819 / 9 / 602 | 266 / 2 / 237 |

Within generator, the CWR rule lost 39 credits over 994 strict pairs: `(117 − 195) / (2 × 994) = −0.03924`. The screen required a gain of at least 0.02 over direct alone and performance at least as high as both fixed tie-break controls within generator. The CWR rule improved over direct in the third within-cohort, same-generator view, but still trailed the word-count tie-break there. The observed word-count results do not establish that longer backstories are more playable or that length is suitable as a general grading rule.

The paired 95% story-bootstrap ranges for **direct then CWR minus direct alone** were [−0.03035, +0.00331] overall and [−0.07732, −0.00374] within generator. The 2,000 draws resample stories within cohort and generator, holding the observed expert means fixed. They do not quantify variation across new experts, datasets, generators or judging runs. Pairs share stories; experts and source material recur across cohorts. The within-cohort rows are subsets and do not sum to the all-cohort same-generator row, which also includes cross-cohort pairs. The combined orderings are not new numerical scores; the original score distributions and floor/ceiling counts are unchanged.

The rule and screen were set before this analysis ran, after earlier results on the same cases were known. This is exploratory, same-source evidence for tabletop playability. It supplies neither independent confirmation nor a claim about general writing quality or rubric promotion. No individual records or texts are released. This analysis used the already-projected expert means and existing design metadata, without opening the archive's individual-rating member or making new model calls.

The [aggregate](aggregate.json) retains all 14 pair views, all tie partitions and conditional intervals for each comparator. To reproduce it, run `python -I -B project.py RETAINED_AGGREGATE NEW_OUTPUT`. The [projection](project.py) requires the exact retained aggregate, recalculates count-based credits and the fixed screen, and carries forward the stored interval bounds. It does not reproduce the earlier case-level analysis or intervals from public data. A separate recount using the same case join matched all three methods' direct-tie outcome counts in all 14 views.
