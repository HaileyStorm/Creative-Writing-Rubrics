# HANNA balanced development comparison

On 24 prompt groups and 48 stories, the child20 six-dimension judge had lower mean absolute error against existing human annotation means than the baseline (0.89688 versus 1.27199). A post-hoc constant score of 3 on every dimension had lower error still (0.82407). The constant is a simple numerical control, not a judge, and ties every pair.

This is an amended development panel, not a fresh confirmation. The original 25-group primary did not complete; its first group remains excluded and its failure retained. The remaining 24 groups produced 96 baseline/candidate cells, two stories per prompt group and six dimensions per cell. The declared primary weights dimensions equally, the two stories equally within each group, then groups equally. Each human reference is a previously stored mean of three annotations. Both model arms reported coverage for all 288 dimension slots; coverage is not independently verified correctness.

| Result | Baseline | Child20 | Constant 3 |
| --- | ---: | ---: | ---: |
| Equal-group mean absolute error | 1.27199 | 0.89688 | 0.82407 |
| Same-prompt ordering agrees with human composite | 11/24 | 11/24 | 0/24 |
| Same-prompt ordering reverses human composite | 8/24 | 13/24 | 0/24 |
| Same-prompt ordering ties on strict human pairs | 5/24 | 0/24 | 24/24 |

Child20 had lower group MAE in 21 groups and higher in three; this does not imply better ranking. The pair-order calculation is a separate post-hoc diagnostic using an equal-six-dimension story mean; it is not a separately collected human overall rating. The constant-three comparison is also post hoc and was not fitted during that computation. Its fixed value is not the midpoint of the declared 0–5 model scale.

These direct six-dimension judge outputs are not the full canonical CWR leaf-bank score. The panel was amended after failure; earlier reference exposure and native provider authenticity are not independently established. Groups, stories, dimensions and annotators are dependent, and the stored reference means include prior floating-point rounding. The data do not establish independent confirmation, population performance, causal improvement, model superiority or candidate promotion.

`aggregate.json` contains aggregate counts and exact ratios only. The public projection `project.py PRIVATE_STUDY_ROOT NEW_OUTPUT.json` verifies three retained aggregate hashes and checks their shared panel bindings and arithmetic. The private input aggregates and original study records are not included; the projection does not reread individual judgments, replay provider receipts or reproduce the original collection.

A further fixed-rule comparison applies the previously selected V11 post-hoc calibration, baseline +1 clipped to [1,5], to the same 48 stories. Its equal-group MAE is **0.75000**, compared with 0.89688 for child20 and 0.82407 for the constant 3. The shifted baseline has lower MAE than child20 in 20 of 24 groups, and lower MAE than constant 3 in 14 of 24. No baseline score was clipped at the upper bound. These are paired group error comparisons, not ranking comparisons. This rule was chosen after earlier development results and is evaluated on an amended, previously opened panel; it does not establish prospective calibration, independent confirmation, or promotion.

`aggregate-shift.json` contains this aggregate-only comparison. `project-shift.py PRIVATE_AGGREGATE NEW_OUTPUT` verifies and projects the retained private aggregate; it does not reconstruct the original study or expose individual scores.

The shift did not change the baseline's same-prompt ordering on this panel. The original scores were within [0,5], and no shifted score exceeded 5, so clipping changed none: every six-dimension story mean increased by exactly one. Consequently its ordering still agrees with the human composite on 11 of 24 pairs (8 reversed and 5 tied). The lower absolute error is an improvement on this panel's calibration metric; it does not demonstrate improved discrimination or ranking.
