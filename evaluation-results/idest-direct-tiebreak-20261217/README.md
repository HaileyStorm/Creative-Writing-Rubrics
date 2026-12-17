# IDEST comprehensibility: direct-first tie-break sensitivity

On 70 of 72 planned stories from the previously evaluated IDEST holdout, direct ratings tied on 212 of the 368 within-language pairs with a strict reader-mean ordering. Breaking those ties with the experimental CWR confidence projection agreed with the reader ordering on 114, opposed it on 64, and remained tied on 34.

| Ordering rule | Equal-language pairwise credit |
| --- | ---: |
| Direct rating | 61.76% |
| CWR confidence projection | 67.25% |
| Direct, then projection on ties | 68.54% |
| Inverse word count | 59.08% |

Credit assigns one point for agreement, half for a tie and zero for the reverse; each of the six original-language groups has equal weight. The hybrid improves on direct by 6.78 percentage points in this sample. A 5,000-draw story-within-language bootstrap, conditional on the observed reader means, gives approximately −0.04 to +13.58 points. The hybrid is 1.29 points above projection alone in the sample; no advantage over projection alone is established.

This rule was chosen after seeing results on the same source and is a candidate for a future prospective comparison, not a validated replacement or calibrated score. The stories and reader means were previously examined, pairs share stories and may share readers, and two cases remain held. The bootstrap does not resample readers or sources. The study concerns perceived comprehensibility of screened English translations, not general literary quality. The original reference ties, missingness, controls, context and limitations remain in the [holdout report](../hbq-idest-comprehensibility-holdout-20261214/README.md).

The aggregate and `project.py` reproduce this public projection from the hash-pinned private aggregate; they contain no individual stories, model outputs or reader records. An independent calculation reproduced all six language partitions and the hybrid point estimate; it did not independently rerun the bootstrap. No new provider requests or human ratings were collected.
