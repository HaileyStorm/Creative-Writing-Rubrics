# Plot-outline preference pilot

The existing CWR coarse-outline bundle did not produce an eligible matched comparison on this small pilot. Of 30 completed outline judgments, 24 were **PROVISIONAL** and six were **SCORED**. Only one of the 15 completed pairs had two eligible CWR scores, and that pair's reader expressed a tie. Thus **zero of the ten strict reader-preference pairs** had a comparable CWR pair. This is a coverage and feasibility result, not a measured loss or win in human alignment.

The 16 pairs were selected before reading their human responses from the author-released [DOC story-generation annotations](https://github.com/facebookresearch/doc-storygen-v2). The third pair was interrupted and remains missing; no replacement or retry was used. One reviewer compared two outlines for each premise. Their identity, possible overlap across pairs and prior exposure are unknown. This is a small, exposure-qualified development pilot, not independent confirmation or evidence about completed stories.

Each outline was judged using the existing `default.coarse_outline` bundle with the premise and an outline task contract. The direct comparator judged the two plots together in both orders. Word count is a simple longer-outline control. CWR and the direct comparator had different inputs and costs; the reader's comparison is not a general quality rating. The 270 completed model-request receipts and scoring were checked before predictions were frozen; only then were the selected Q1 and Q5 reference values projected. One earlier failed request and its pair remain excluded. Individual outlines, judgments and reader responses are not published here.

## Primary question: which plot is more interesting?

Of 15 available human responses, ten chose one plot and five expressed a tie (two both interesting and three neither interesting). The following method-specific results use only the ten strict human choices. Direct disagreement between presentation orders is shown as unavailable, not forced to a winner.

| Method | Agree | Model tie | Oppose | Order-discordant | No eligible prediction | Credit / denominator |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CWR whole-outline score | 0 | 0 | 0 | — | 10 | unavailable / 0 |
| Direct, both orders agree | 4 | 0 | 2 | 4 | 0 | 0.667 / 6 |
| Direct, original order | 7 | 0 | 3 | — | 0 | 0.700 / 10 |
| Direct, reversed order | 5 | 1 | 4 | — | 0 | 0.550 / 10 |
| Longer outline | 6 | 0 | 4 | — | 0 | 0.600 / 10 |

Credit gives a model tie half credit. The direct both-order figure is conditional on its six non-discordant cases and is not directly comparable to a figure on all ten; the preplanned common subset with CWR has no cases. Across all 15 completed pairs, direct judgments selected the same plot in both orders ten times and disagreed five times. These counts and the original-order asymmetry make presentation sensitivity visible; they do not determine which order is correct. Single-reviewer labels, small sample and potentially shared reviewers limit interpretation.

## Why scores were unavailable

All 24 provisional outlines had saved weighted coverage below the bundle's 0.90 minimum. Across the 30 outlines, saved coverage ranged from 0.7665 to 0.9406. Ten pairs had neither outline scored, four had one scored and one had both scored. Among provisional outlines, unassessed judgments included 102 `CANNOT_ASSESS` decisions in proportion, 61 in project, 52 in promise, 51 in arcs and 24 in skeleton; the separate `NOT_APPLICABLE` counts are in the aggregate. Counts cover different questions and outlines, not independent errors. The normal scorer distinguishes these states: an inapplicable item is not the same as an assessable but unknown item. We have not established that a particular judgment is wrong or that reducing the threshold would produce valid scores.

For the secondary Q5 about identifying with or caring for characters or events, eleven reader choices were strict and four tied. No strict pair had two eligible CWR character-domain predictions under the same status rule; the longer-outline control agreed on six of eleven. Character structure and reader caring are different constructs. This result points to a need for an outline-appropriate, empirically evaluated coverage or applicability design; it does not authorize relabeling historical provisional scores or weakening existing admission.

## Post-hoc score-bound sensitivity

As a sensitivity only, we compared each pair's saved lower and upper score bounds, including provisional scores, and called an order strict only when the ranges did not overlap. Three of 15 pairs had such an order and 12 overlapped; the smallest nonoverlap was 0.1216 points on the reported 0–100 scale. Of the ten strict human choices, two had a nonoverlapping score order: one agreed and one opposed; the other eight overlapped. This does not admit a provisional score or supply a usable full-coverage benchmark. The bounds reflect the scorer's treatment of the saved assessed, unassessed and applicable states, not uncertainty about model judgments or human preferences; they are not confidence intervals. This check was chosen after seeing the coverage result. [Aggregate](interval-sensitivity.json) and `interval_sensitivity.py` use the same retained private freeze and selected references.
## Reproduction and limits

[Aggregate analysis](analysis.json) and [coverage recount](coverage-recount.json) contain counts and hashes, not individual stories or reference answers. The original source bytes, frozen predictions and selected reference projection remain private. `analyze_continuation_v1.py` and `recount_coverage_v1.py` are provided for execution inside the retained private study directory with the exact frozen inputs; the latter independently recounts primary pair partitions and coverage from those same inputs. It does not independently authenticate native execution or human labels. The analysis records conditional bootstrap machinery, but no common-subset confidence interval exists because the common subset is empty.

The exact retained original continuation joined successfully; the tool returned no chunk identifier, which is recorded as unavailable rather than fabricated. A separate freezer checked the 15 pairs before the reference projection. This pilot does not establish why each question was unassessable, reader reliability, a population effect, tool disablement beyond the retained native evidence, or a release decision.
