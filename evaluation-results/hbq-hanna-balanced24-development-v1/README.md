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

The same comparison by dimension shows why the overall averages should not be treated as uniform improvement. The table reports equal-group mean absolute error; lower is better.

| Dimension | Baseline | Baseline +1 | Child20 | Constant 3 |
| --- | ---: | ---: | ---: | ---: |
| Relevance | 1.2326 | 0.6771 | 1.0590 | 0.7708 |
| Coherence | 1.8889 | 1.0764 | 1.0132 | 0.5069 |
| Empathy | 1.1181 | 0.6806 | 0.7431 | 0.9375 |
| Surprise | 0.7604 | 0.6562 | 0.6347 | 1.1319 |
| Engagement | 1.4410 | 0.7396 | 1.0431 | 0.7361 |
| Complexity | 1.1910 | 0.6701 | 0.8882 | 0.8611 |

The shifted baseline has lower error than the constant on four dimensions, while the constant has lower error on coherence and slightly on engagement. Child20 has lower error than the shift on coherence and surprise. These post-hoc descriptive contrasts reuse the same 48 development stories and annotations; they are not independent tests, a human validation of the full CWR rubric, or a reason to promote a candidate. [Aggregate values and paired-group counts](aggregate-dimension-v1.json) retain exact ratios. The source-bound private analyzer has SHA-256 `3fa65e94727ecea409fbaa350a1af074d73ad30dc407f64ae2dbc820fa446b02` and recomputed the earlier four overall MAEs before producing this breakdown; it is not a replay of the original provider calls.


A post-hoc sensitivity resampled the same 24 prompt groups, with both stories and all six dimensions retained together. The table shows the mean paired difference in group MAE (shifted baseline minus comparator) and the 2.5th–97.5th percentile range from 20,000 resamples with seed 20261211. Negative values favor the shifted baseline on this error metric.

| Comparator | Mean MAE difference | Conditional resampling range |
| --- | ---: | ---: |
| Baseline | -0.5220 | [-0.6725, -0.3588] |
| Child20 | -0.1469 | [-0.2297, -0.0549] |
| Constant 3 | -0.0741 | [-0.2327, 0.0891] |

The range against constant 3 includes differences in both directions. These are conditional, post-hoc Monte Carlo sensitivities for the observed groups, not population confidence intervals, probabilities of superiority, causal effects, or independent confirmation. Prompt groups are treated as exchangeable for this calculation; shared writers and annotators, nonrandom selection and prior exposure are not modeled. The calibration shift leaves ranking unchanged, as noted above. [Aggregate and calculation details](aggregate-bootstrap-v1.json); the source-bound private analyzer is identified by SHA-256 `bcd7190ecee71c841b0496890b2a7b96d11ccb0938e560faed8d0720edf5f346` and uses previously opened data that are not redistributed.


## Saved coherence feature comparison

For the same 48 stories, we matched an [author-provided text-feature inventory](https://github.com/grmarco/the-reader-is-the-metric) by exact text SHA-256. The fixed feature is mean embedding similarity between neighboring period-separated segments; higher similarity was treated as higher coherence. This is not a full quality score, and its historical computation is not independently authenticated. The comparison uses the already-opened human **coherence** mean, not the six-dimension composite above.

| Method | Spearman with coherence reference | Within-prompt agreement credit | Prediction ties |
| --- | ---: | ---: | ---: |
| Direct baseline coherence rating | −0.032 | 0.438 | 15 |
| Direct child20 coherence rating | −0.158 | 0.438 | 4 |
| Saved adjacent-similarity feature | −0.293 | 0.458 | 0 |
| Token count | 0.159 | 0.583 | 0 |
| Raw type/token ratio | 0.396 | 0.583 | 0 |

Each same-prompt pair gets one point for matching the human-mean order, zero for the opposite, and half a point for a tie in either order. Six of the 24 reference pairs are tied. The two direct arms are six-dimension model ratings, not full CWR leaf-bank scores; the text feature and lexical controls have different inputs and scales. This is a post-hoc comparison on the same previously opened, amended development panel; shared prompts and annotators, source exposure, derived metric provenance and context differences limit interpretation. It does not establish independent confirmation, causation, general superiority or a reason to promote a rubric candidate.

[Aggregate values](aggregate-coherence-feature-v1.json) contain no individual texts or ratings. `project-coherence.py PRIVATE_AGGREGATE` verifies and projects the retained aggregate; it does not reconstruct the underlying data or authenticate the external metric's execution. The source-bound private analyzer has SHA-256 `2c0c94ed6cd4e23aa74caccd4c8d3e4dd8c1f225357405721c7b08cc5dd98bc2`; it verified the original 48-story panel and reproduced the prior coherence MAEs before calculating the matched comparison.

A separate [matched external evaluator comparison](../hbq-hanna-external-qwen-20261216/README.md) covers 15 of these 48 stories, including a fine-tuned model whose stated training inputs contain every matched prompt.
