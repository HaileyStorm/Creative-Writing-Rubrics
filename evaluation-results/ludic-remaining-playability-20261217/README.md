# Remaining-item playability comparison

This fixed follow-up compares CWR and a direct playability judgment against expert ratings on 48 remaining LudicMetrics backstories. All 48 planned model comparisons completed; 43 had at least three expert ratings and are included. Five had insufficient ratings. Predictions and the source LPI were frozen before the selected expert ratings were projected.

Pair credit is the fraction of strictly ordered expert-mean pairs that a method orders correctly, with half credit for a method tie. Expert-mean ties are excluded. The comparisons share stories and are not independent observations.

| Comparison | Strict pairs | CWR | Direct | Source LPI | Word count |
| --- | ---: | ---: | ---: | ---: | ---: |
| All generators | 859 | 0.594 | 0.662 | 0.548 | 0.407 |
| Same generator | 168 | 0.583 | 0.521 | 0.443 | 0.503 |
| Different generators | 691 | 0.596 | 0.697 | 0.574 | 0.384 |

There were 44 excluded expert-mean ties overall, including 12 within generator. CWR and direct tied 238 and 230 of the 859 strict pairs, respectively. Exact and inclusive outer-10% ceiling counts were 10/43 for CWR and 3/43 for direct; neither had a floor or near-floor score. Endpoint rates are on these methods' own declared ranges.

**The frozen exploratory screen failed.** Direct led CWR overall by 0.069, but trailed it by 0.063 within generator, contrary to a prespecified requirement. A 2,000-draw story-within-generator bootstrap gives an overall direct-minus-CWR 95% interval of −0.008 to +0.142; experts were not resampled. This interval does not resolve the within-generator failure.

These are remaining items from the same source as earlier development studies, with a shared expert pool. Candidate selection used earlier results; model exposure to the source is unknown. The source LPI, CWR and direct judgment use differing constructs and inputs. This is not independent-source confirmation, a general quality ranking, or evidence for promoting a rubric. The frozen [aggregate](aggregate.json) and independently computed [pair recount](recount.json) contain no individual stories or ratings. `python verify.py` checks their published arithmetic and agreement; private source data and model receipts are needed to reproduce the original analysis. The recount does not independently authenticate those inputs or reproduce the bootstrap.
