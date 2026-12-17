# Playability across all three matched Ludic cohorts

This post-hoc analysis combines the three previously reported selections from the same LudicMetrics source. On the 105/120 backstories with both model scores, source index and at least three expert ratings, the direct playability judgment orders expert means more accurately overall than the nine-question CWR character-sheet score. The result is less consistent within generator: direct leads in each of the first two cohorts but trails CWR in the last cohort, which failed its frozen screen.

Pair credit gives one point for ordering a strict expert-mean pair correctly and half a point for a model tie. Human-mean ties are excluded. The same 105 stories are used by each method; story pairs and shared experts are dependent.

| Comparison | Strict pairs | CWR | Direct | Source LPI | Word count |
| --- | ---: | ---: | ---: | ---: | ---: |
| All cohorts, all generators | 5,170 | 0.527 | 0.676 | 0.590 | 0.483 |
| All cohorts, same generator | 994 | 0.464 | 0.555 | 0.495 | 0.511 |
| All cohorts, different generators | 4,176 | 0.542 | 0.705 | 0.613 | 0.476 |
| First cohort, same generator | 107 | 0.336 | 0.556 | 0.458 | 0.495 |
| Second cohort, same generator | 80 | 0.375 | 0.581 | 0.675 | 0.538 |
| Remaining-item cohort, same generator | 168 | 0.583 | 0.521 | 0.443 | 0.503 |

The pooled table excludes 290 tied expert-mean pairs. On the 5,170 strict pairs CWR/direct/LPI/words produce 1,736/1,430/342/19 ties, respectively. The cohort rows use within-cohort pairs; the all-cohort rows also include cross-cohort pairs, so the rows are overlapping views, not separate samples. The selections contributed 33/36, 29/36 and 43/48 cases. Three first-cohort and five second-cohort cases had insufficient reference ratings; two second-cohort model-incomplete cases had references left unopened; five final-cohort cases had insufficient reference ratings.

Both CWR and direct had five distinct scores. Exact and inclusive outer-10% ceiling counts were 26/105 and 12/105 respectively; both had zero floor and near-floor scores. LPI had no exact ceiling and one near-ceiling score; word count has no fixed floor or ceiling. A 2,000-draw story bootstrap stratified by study and generator gives direct-minus-CWR 95% intervals of [0.091, 0.209] pooled and [0.013, 0.164] for same-generator pairs. It conditions on the observed expert means rather than resampling experts. Those pooled intervals do not erase the last cohort's prespecified within-generator failure.

The selections share a source and expert pool; the candidate and earlier comparisons had already been examined when this synthesis was chosen. The cohorts may differ in their judging runs and input distributions. Source exposure or model training overlap is unknown. Direct playability, CWR's character-sheet questions and the supplied source LPI are distinct constructs. This analysis establishes neither independent-source confirmation nor general literary quality, calibration, revision utility or a promoted replacement.

The [aggregate](aggregate.json) gives full pair partitions, endpoint rates, bootstrap and input commitments. [analyze.py](analyze.py) regenerates it with the retained private prediction and selected-reference files: `python analyze.py RESEARCH_ROOT OUTPUT_JSON`. It verifies source hashes, disjoint selected IDs and story hashes, source generator metadata, and agreement with the prior published within-cohort partitions before combining. It reads the source archive's story metadata, not its human-rating member; no new reference ratings or model calls were used. Individual texts and scores remain private. See the [earlier pooled analysis](../ludic-pooled-playability-20261217/README.md) and [remaining-item report](../ludic-remaining-playability-20261217/README.md) for their study-specific methods and limits.
