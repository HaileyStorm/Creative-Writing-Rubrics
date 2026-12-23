# IDEST comprehensibility: multilingual holdout

Confidence weighting raised agreement with reader rankings from **0.5664 to 0.6725** on a reserved IDEST sample. It also scored above a direct comprehensibility rating (0.6176) and inverse word count (0.5908). The projection tied fewer pairs, but its performance varied by language. In Spanish, it scored 0.4769, below the canonical 0.5000 and the inverse word count control's 0.8846.

The plan reserved 12 translated micro-stories in each of six original language groups. It excluded 60 earlier selections and known or plausibly related source examples. Predictions were frozen before opening the selected English-reader mean comprehensibility ratings. Grading used GPT-6.1 Sol at high effort. The projection kept the canonical judgments and weights, used the judge's confidence for YES and one minus confidence for NO, and excluded unassessed criteria. Direct used a separate 1–9 rating; inverse word count ranks shorter stories higher.

Of 72 planned stories, **70** had all predictions and a reader mean. The other two cases remained held and were excluded without replacement. Of 396 planned pairs, 22 lacked predictions and six had equal reader means, leaving **368 strict pairs** shared by all methods. Correct ordering earned 1, a predicted tie 0.5, and reverse ordering 0. The headline score averages the six language credits equally. Counts below are pooled across languages, so their pooled credit can differ from the headline.

| Method | Equal-language credit | Matches | Ties | Reversals | Near floor / near ceiling |
| --- | ---: | ---: | ---: | ---: | ---: |
| Canonical seven-criterion score | 0.5664 | 55 | 307 | 6 | 0 / 64 |
| Confidence projection | 0.6725 | 230 | 36 | 102 | 0 / 64 |
| Direct comprehensibility rating | 0.6176 | 122 | 212 | 34 | 0 / 37 |
| Inverse word count | 0.5908 | 215 | 6 | 147 | — |

The endpoint counts use the bottom and top 10% of each bounded scale, inclusive, for the same 70 cases. The projection tied just 36 of 368 pairs versus 307 for the canonical score, even though both placed 64 of 70 stories near the ceiling. Fewer ties also meant more reversals.

The projection gained **10.61 percentage points** over canonical and **5.49 points** over direct. The pre-set practical screen required at least ten common cases per language, a gain of at least five points over canonical, and a deficit of no more than three points against direct. This sample met all three conditions. A 2,000-draw paired bootstrap resampled stories within each language; its central 95% ranges were +2.06 to +18.49 points versus canonical and −2.20 to +12.81 versus direct. These are descriptive ranges for this selected sample. Pairs share stories and may share readers; the bootstrap does not establish a population effect or a reliable advantage over direct.

All 70 completed cases were replayed from saved receipts. The original 49-case prefix lacks a process join; the 21-case continuation has a recorded completion. This is a **within-source holdout** for comprehensibility. Prior reader overlap, model exposure, and exact reader presentation remain uncertain. It does not establish cross-dataset validation, calibrated confidence, or improvement in whole-work literary quality.

Run `python -B reproduce.py` beside [aggregate.json](aggregate.json) to recompute language-weighted credits, pooled counts, and the practical screen from the published counts. With authorized access to the retained source aggregate, `python -B reproduce.py --project PATH` regenerates the public JSON after checking the source hash. The bootstrap and occupancy summaries come from the retained case-level analysis; this package cannot reproduce them from public counts. It contains no story text, individual ratings, or individual model results.

Source: [IDEST dataset article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9544016/).

## Post-hoc comparison on mapped absolute scales

The ranking result does not establish that the projection's values match readers' ratings. For a descriptive comparison on the same 70 stories, map canonical 0–100 to 0–1, retain the projection on 0–1, and map both the direct 1–9 rating and reader mean to 0–1. Equal-language mean absolute error is **0.1869 canonical**, **0.1632 projection**, **0.1356 direct**, and **0.2975** for a fixed 0.5 midpoint; lower is better. The projection is closer on 41 of the 70 stories and direct is closer on 29, but direct has the lower *equal-language mean error* because the sizes of errors and language weights differ. Canonical and projection are above the mapped reader mean on all 70 stories; direct is above on 69 and below on one.

A paired 5,000-draw story bootstrap within each language gives descriptive 95% percentile ranges of **+0.0147 to +0.0402** for projection-minus-direct error and **−0.0277 to −0.0200** for projection-minus-canonical error. These are conditional on the selected stories and fixed reader means; readers, source selection and the two held cases are not resampled. The comparison was chosen after the ranking results and assumes the endpoints and spacing of different scales can be aligned. The projection is built from self-reported confidence rather than a requested reader rating. These figures do not establish probability calibration, population-wide error, or independent confirmation.

The [aggregate](absolute_scale.json) and [reproducer](absolute_scale.py) use only the previously frozen private predictions and selected reader means. To reproduce: `python -B absolute_scale.py --study-root <private-study-root> --output <new-file.json>`. No new model judgments or reader ratings were collected.

## Post-hoc source-specific offset

We fitted one global offset using the earlier 35-story IDEST development sample: the equal-language mean of reader-minus-projection was **−0.1650** on the mapped 0–1 scale. We then applied that same offset to the 70 later stories, clipping to 0–1. As a stronger simple control, we also fitted a **constant reader mean of 0.8042** on the same earlier sample. No judge model was retrained.

| Predictor on later 70 stories | Equal-language mean absolute error |
| --- | ---: |
| Original confidence projection | 0.1632 |
| Projection plus earlier-sample offset | 0.0488 |
| Earlier-sample constant reader mean | 0.0632 |
| Direct rating | 0.1356 |

No later case was clipped, so the offset changed no within-language pair order or ranking credit. A paired 5,000-draw bootstrap resampling stories separately in each cohort and language, and refitting the offset and constant each draw, gave a descriptive 95% range of **−0.0222 to −0.0076** for shifted-minus-constant error and **−0.1007 to −0.0711** versus direct. The shift's error was below the constant in each observed language group.

This analysis was designed **after both sets of reader outcomes were already open**. The later stories are text-distinct, but the same source, populations, rating scale and possibly readers are shared; it is not independent confirmation. The offset uses human reference data and is not available for an unrelated source without such data. The affine mapping assumes comparable endpoints and spacing; the bootstrap does not resample readers or sources. It demonstrates that a source-specific offset can improve this descriptive scale match, not a generally calibrated probability or a deployable correction. The earlier ranking screen, missing cases, and all original predictions remain unchanged.

[Aggregate](source_shift.json); with both retained private study directories, reproduce with `python -B source_shift.py --training-root <earlier-study> --holdout-root <holdout-study> --output <new-file.json>`. The script verifies the frozen input hashes and exact-text non-overlap; it does not authenticate rater independence or provider execution.

### Where the ranking gain came from

Of 307 canonical ties on strict reader pairs, confidence agreed with readers on **174**, disagreed on **97** and left **36** tied. It preserved all 55 correct rankings and corrected one of six errors. These are pooled counts; the headline weights languages equally. Among canonical ties German contributed 42 agreements versus 11 oppositions, Portuguese 41 versus 13, and Spanish 28 versus 31. The gain came mainly from ordering previously tied stories, even though the near-ceiling count stayed at 64.

The [natural-story clarity comparison](../shared-character-natural-followup-20261216/REPORT.md#where-the-standalone-projection-lost-agreement) found the opposite balance using the same projection. This post-hoc contrast cannot isolate language, reader question or story selection. It does not establish independent repeatability or justify a default change. Run `python -B transitions.py PRIVATE_HOLDOUT_DIRECTORY` to recompute the [transition counts](transitions.json) from the two hash-bound files used by the scale analysis.
