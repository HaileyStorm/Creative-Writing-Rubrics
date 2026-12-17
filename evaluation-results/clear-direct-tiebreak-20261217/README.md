# CLEAR reading-ease: direct-first tie-break sensitivity

On 30 previously evaluated literary excerpts, direct ratings tied on 259 of 435 pairs with a strict teacher-estimated reading-ease ordering. Breaking those ties with the experimental CWR confidence projection agreed with that ordering on 112, opposed it on 117, and remained tied on 30.

| Ordering rule | Pairwise credit |
| --- | ---: |
| Direct rating | 47.93% |
| CWR confidence projection | 46.09% |
| Direct, then projection on ties | 47.36% |
| Flesch reading ease | 62.53% |
| Inverse word count | 54.71% |

Credit assigns one point for agreement, half for a tie and zero for the reverse. The hybrid-minus-direct difference is −0.57 percentage points; a 5,000-draw passage bootstrap conditional on the observed estimates gives approximately −8.29 to +7.74 points. It does not demonstrate a gain on this sample. Unlike the separate [IDEST sensitivity](../idest-direct-tiebreak-20261217/README.md), the reference here is a teacher-fitted estimate of student reading ease, not reader-reported comprehensibility. Different samples, targets and instructions prevent attributing the contrast to one cause.

The tie-break was selected after examining these results; it is not prospective validation, a calibrated score, or evidence about overall writing quality. Pair comparisons share excerpts and authors and may share raters. The bootstrap does not resample teachers, readers or sources. Refer to the [original CLEAR report](../hbq-clear-literary-readability-20261216/README.md) for the selection, comparison conditions, source limitations and earlier failed screen.

The aggregate and `project.py` reproduce this public projection from the hash-pinned private aggregate; no excerpt, model response or individual reference is included. An independent calculation reproduced all five published baseline partitions and the hybrid point estimate; it did not independently rerun the bootstrap. No new model request or human reference was collected.
