# Shared-Character clarity: natural-story follow-up

The seven-criterion confidence tie-break **did not meet** the frozen improvement screen. On the same 32 source-labeled human-written stories, its half-tie agreement with the reader-mean clarity order was **0.4509**, versus **0.4893** for direct clarity and **0.4530** for direct followed by longer text. The candidate fell 0.0385 below direct and 0.0021 below the length tie-break; the protocol required at least +0.03 over each. This is a negative within-source development result, not an independent confirmation or a reason to promote the candidate.

The selection excluded all 12 stories from the earlier [development comparison](../shared-character-clarity-development-v1/README.md). The tie-break was chosen after the earlier result. A fixed salted ID ordering selected these 32 before their rating values were interpreted; the complete reference CSV had already been decoded in memory. Both arms used the same text. Current-account Sol/high with tools disabled was requested; 64 saved first-attempt receipts were replayed and predictions frozen before analysis. Receipt replay binds recorded local evidence, not backend identity or physical transmission count.

All 32 planned cases have both predictions and a valid reader mean. Of 496 unordered pairs, 28 reader-mean ties are excluded, leaving **468** common strict-reference pairs. An agreement earns one, a predicted tie half and a reversal zero.

| Method | Agree | Tie | Oppose | Credit |
| --- | ---: | ---: | ---: | ---: |
| Direct clarity | 80 | 298 | 90 | 0.4893 |
| Direct, then seven-criterion confidence | 195 | 32 | 241 | 0.4509 |
| Direct, then longer text | 208 | 8 | 252 | 0.4530 |
| Seven-criterion confidence | 192 | 33 | 243 | 0.4455 |
| Longer text | 219 | 10 | 239 | 0.4786 |

The seven-criterion tie-break resolved 266 of the 298 direct ties and left 32 tied. More discrimination did not improve agreement on this panel. The direct and seven-criterion prompts measure related but different constructs; model confidence is not an established probability. These are shared stories and potentially shared readers, not 468 independent observations. Source labels and the exact reader presentation have not been independently authenticated; the earlier file exposure and same-source selection limit interpretation. No new human labels were collected.

## Reader-rating agreement: post-hoc diagnostic

The 32 stories had 199 existing clarity ratings, four to seven per story. Among 530 pairs of ratings on the same story, 129 were exactly equal. For a separate ordering check, pair every rating on one story with every rating on another. Of 19,171 such rating-pair slots, 5,593 tied and 13,578 were strict. On the strict slots, direct received 0.5080 half-tie credit, the direct-then-seven rule 0.5073, and direct-then-longer 0.5027. The mean of the other ratings for each story, excluding the selected rating on each side, received 0.4639. This peer mean uses multiple ratings and is not a single-reader comparison or a human ceiling.

As a second descriptive check, randomly split each story's ratings into two groups 1,000 times. In each split, use the first group's mean to order pairs and measure the second group's half-tie credit on first-group-strict pairs. Median credit was 0.4600; the middle 95% of these *dependent splits of the same fixed panel* ranged from 0.3718 to 0.5610. This range is not a confidence interval. Reader IDs are unavailable, so the two groups are disjoint by rating row but may share a reader across stories; pairs and splits reuse stories and ratings. Strict individual-rating slots are selected by observed disagreement and are not elicited pairwise votes. These checks indicate limited clarity-order stability in this selected panel; they do not isolate its cause, establish a general reader-reliability ceiling, or overturn the failed pre-set model screen.

The [aggregate](reader-reliability-v2.json) and [reproducer](reader_reliability.py) contain no story text or individual ratings. With the retained private study directory and reference CSV, run `python reader_reliability.py --study-dir PRIVATE_STUDY --reference PRIVATE_CSV --output NEW_FILE.json`. The script checks the original input hashes and reproduces the original mean-based pair partitions before computing the new diagnostics. A separate rating-frequency recount matched the direct, tie-break and other-ratings-mean partitions and tied-slot count; it does not authenticate reader identity or source presentation.

[Prespecified protocol](PROTOCOL.md) · [Aggregate counts and input commitments](aggregate.json) · [Arithmetic checker](check_aggregate.py). Run `python check_aggregate.py` in this directory to verify the displayed partitions, credits and frozen screen. It checks the public aggregate, not the private records, native receipts or source-to-rating join; private stories and individual judgments are not published.

## Criterion saturation: post-hoc diagnostic

A census of the original saved seven-criterion judgments found 188 YES, four NO and 32 NOT_APPLICABLE among 224 judgments. Five criteria were YES on every story, intentional-difficulty was NOT_APPLICABLE on every story, and sentence-meaning was YES on 28 and NO on four. Of 192 assessed judgments, 133 carried reported confidence 0.99 and one 1.0. The confidence projection thus produces additional distinctions on this panel even where almost all verdict states are constant; these distinctions are not established as calibrated or useful. This descriptive finding does not prove a cause of the failed screen, criterion redundancy, or generalization beyond this selected development panel.

The [aggregate census](criterion-census.json) contains no story text or individual judgments. With the retained private study and frozen predictions, run `python criterion_census.py --study-dir PRIVATE_LIVE_V1 --freeze PRIVATE_PREDICTIONS.json`. The script checks the saved prediction commitment, each completion commitment and each verdict-file hash; it does not inspect reader ratings or authenticate the model backend.

## Verdict-only versus confidence tie-break: post-hoc diagnostic

On the same 468 strict reader-mean pairs, using the canonical seven-criterion score only to break direct-score ties gave 87 agreements, 286 ties and 95 oppositions, or **0.4915** half-tie credit. The previously studied confidence tie-break gave 195 agreements, 32 ties and 241 oppositions, or **0.4509**. Direct alone scored **0.4893**. Of the 298 direct-score ties, the canonical score resolved 12 (seven agreements and five oppositions), while the confidence projection resolved 266 (115 agreements and 151 oppositions). It therefore made many more distinctions but did worse on those tied pairs of this particular panel.

This comparison was chosen after the results were known; the direct-tie subset is selected by model predictions. The canonical and confidence projections have different score geometries and applicability handling, and these shared-story pairs are dependent. The result does not show that confidence causes the errors, that the verdict-only tie-break will generalize, or that either rule should be promoted. The [aggregate](verdict-vs-confidence.json) and [reproducer](verdict_vs_confidence.py) contain no individual stories or ratings. With the retained private inputs, run `python verdict_vs_confidence.py --prediction PRIVATE_PREDICTIONS.json --selection PRIVATE_SELECTION.json --reference PRIVATE_REFERENCE.csv`. The reproducer validates the original input hashes, selected story-text bindings and previously published direct/confidence counts; the full reference CSV is decoded.

### Story-level uncertainty for the post-hoc comparison

Resampling the 32 stories 5,000 times gives a conditional 95% percentile interval of **−0.132 to +0.048** for confidence-tie-break minus canonical-tie-break credit; the observed difference is −0.0406. For canonical tie-break minus direct alone, the interval is **−0.011 to +0.017**, around an observed +0.0021. These intervals include both directions. They condition on the observed reader means and selected panel: readers may be shared across stories, and source selection and reference uncertainty are not resampled. They do not establish a general effect, causal mechanism, or candidate improvement.

The [aggregate](verdict-confidence-bootstrap.json) records the seed and resampling rules. With the same private inputs, run `python verdict_confidence_bootstrap.py --analysis verdict_vs_confidence.py --prediction PRIVATE_PREDICTIONS.json --selection PRIVATE_SELECTION.json --reference PRIVATE_REFERENCE.csv`. It reuses the pinned matched analysis and resamples whole stories, rather than treating their pairs as independent observations.

### Where the standalone projection lost agreement

Confidence preserved all 58 correct and 53 incorrect strict canonical rankings. Of the **357 canonical ties**, it agreed with readers on 134, disagreed on 190 and left 33 tied. Those new distinctions account for the entire loss: (134 − 190) / (2 × 468) = −0.0598. In the [IDEST holdout](../hbq-idest-comprehensibility-holdout-20261214/README.md), the same projection resolved more ties correctly than incorrectly. The natural-story study's prediction freezer called the IDEST holdout projection function (source SHA-256 `717f84b696cc389a9fa228e930d3fb4bbf191c863caf1d9c377679e3e7d5e427`). Reader clarity and comprehensibility, prompts, stories and sampling differ. This is a post-hoc comparison of exposed results, separate from the frozen direct-first screen.

| Standalone score, 32/32 | Credit (95% story range) | Match / tie / opposite | Low / high | Mean absolute error |
| --- | ---: | ---: | ---: | ---: |
| Canonical | 0.5053 (0.428–0.587) | 58 / 357 / 53 | 0 / 28 | 0.2431 |
| Confidence | 0.4455 (0.316–0.579) | 192 / 33 / 243 | 0 / 28 | 0.2276 |
| Direct clarity | 0.4893 (0.390–0.584) | 80 / 298 / 90 | 0 / 25 | 0.2246 |
| Shorter first (IDEST control) | 0.5214 (0.394–0.655) | 239 / 10 / 219 | — | — |

Paired 95% ranges for confidence minus canonical, direct and shorter-first credit are −0.167 to +0.048, −0.136 to +0.055 and −0.275 to +0.115. All include zero. Map canonical 0–100 and direct and reader means 1–5 linearly to 0–1, retaining confidence on 0–1. Low/high include the outer tenths. Confidence reduced absolute error versus canonical by 0.0155 (paired reduction 0.0118–0.0195) despite worse ordering. The mapping assumes comparable spacing; it does not establish calibration. Independent repeat grades are unavailable for these arms. Reusing the same leaves cannot measure repeatability.

Run [standalone.py](standalone.py) with the same three arguments as `verdict_vs_confidence.py`. The [aggregate](standalone.json) reports nearest-rank percentiles from 5,000 paired story bootstrap draws conditional on fixed reader means. Neither readers nor source selection are resampled. No ranking benefit transfers clearly enough to recommend the projection as a general default.
