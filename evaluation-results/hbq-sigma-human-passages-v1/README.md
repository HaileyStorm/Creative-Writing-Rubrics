# Human-written passages: a development comparison

This study assessed 25 source-described human-written passages from five selected prompt groups, with five writers per group. A CWR arm judged four selected leaves, and a separately prompted Sol/high arm rated six dimensions on a half-point 1–5 scale. After the original serial run completed, the predictions were frozen and saved native receipts replayed before the selected existing human reviews were interpreted. No new human labels were created.

Within each prompt group, the original analysis compares every passage pair by matching reviewer labels across the two records. The inspected source card does not establish that a label refers to the same person across passages; these original results are conditional on that linkage. The same available slots are used for CWR and the direct arm. A linkage-free sensitivity appears below. Agreement receives one point, opposition zero, and a tie by either the reviewer or model one half; each prompt group's credit is averaged equally. These are **not strict-agreement percentages**. On this panel each of the four dimensions had 250 matched pair/reviewer slots across five groups:

| Human dimension and selected CWR leaf | CWR mean credit | Direct mean credit |
| --- | ---: | ---: |
| Grammar / grammar | 0.536 | 0.614 |
| Coherence / causal chain | 0.512 | 0.626 |
| Language use / distinctive voice | 0.434 | 0.540 |
| Engagement / voice pull | 0.488 | 0.538 |

The source's actual premises were not released, so prompt adherence could not be evaluated. CWR leaves and source rating dimensions are related but not equivalent, and the CWR arm is not a full rubric score. Prompt groups, writers and reviewers recur; the 250 slots are dependent observations. The group selection was fixed without inspecting selected ratings, but source previews and published instructions had already exposed some data, with remaining exposure unknown. These are exploratory development results, not population estimates, independent confirmation, a human reliability ceiling or a basis for promoting a candidate.

The aggregate includes state and rating distributions, matched denominators and tie counts. Its secondary source-model section uses the dataset's model labels, not newly authenticated model executions; the source's full model inputs and backend identities were not independently verified. The dataset's overall rating incorporates other dimensions and is not treated as a separate independent criterion. See the [source dataset](https://huggingface.co/datasets/sigma-ai-research/creative_writing) and [review instructions](https://huggingface.co/datasets/sigma-ai-research/creative_writing/blob/10693dc3a0d592312ad91c7b2d98fad18c82a239/review_guidelines.md) for the original task.

No passage text, individual ratings, writer identifiers or prompt-group identifiers are published. To reproduce the aggregate, run `python recount.py <private-study-directory> --freeze-sha256 0068e0159fad863c0ff0defb1c27b861f86f2a6a5b9edb681dbd9e08f53ac8d1`. It requires the private frozen predictions, plan, comparator addendum and pinned source; it parses source records in memory and prints aggregates only. It does not itself establish the original wrapper join, provider identity, source independence or reviewer provenance. The public output suppresses group identifiers and summarizes the original private analysis, SHA-256 `a9e896ceddddab3ba9f372e75febfdce7b6adff1839a2ad39be1f3fdf208527f`.

## Concentration and ties

The four selected CWR leaves all returned YES or NO for all 25 passages; this is completion of these leaves, not full-rubric coverage. The coherence-related causal-chain leaf returned YES on 24 passages and NO on one. Its predictions tied in 230 of the 250 matched reviewer-pair slots; the direct coherence ratings tied in 80. Those slots repeat passage pairs across reviewers and are not 250 independent comparisons. The grammar leaf returned YES on four passages and NO on 21; the other two leaves returned YES on six and seven passages respectively. A three-case, outcome-selected review found the saved exact quotes in their passages; two raised plausible syntax or typo concerns, while one concerned quotation punctuation and its classification under the grammar leaf is debatable. This review does not establish a judgment error rate.

The direct arm used four distinct coherence values but only two engagement values. Across these four mapped dimensions it used no exact 1 or 5 and no values within the bottom or top 10% of its stated 1–5 scale. This describes its score range, not a lack of errors or an overall CWR floor/ceiling. Differences in scale and criterion meaning remain part of the comparison. Run `python concentration.py` next to the published `aggregate.json` to reproduce the counts in `concentration.json`; it uses only the already-published aggregate.

## Retrospective binary-scale sensitivity

To separate the observed judgments from what a binary ordering can represent on this panel, a post-hoc oracle assigns each prompt's five passages to either of two values in all 32 possible ways. It selects the assignment with the highest original half-tie credit on that prompt's same human reviewer/passage-pair slots, then averages the five prompt maxima. The observed CWR and direct results were independently reproduced on the same slots before enumeration.

| Dimension | Observed CWR | Observed direct | Best fitted binary ordering |
| --- | ---: | ---: | ---: |
| Grammar | 0.536 | 0.614 | 0.650 |
| Coherence | 0.512 | 0.626 | 0.642 |
| Language use | 0.434 | 0.540 | 0.666 |
| Engagement | 0.488 | 0.538 | 0.640 |

These maxima fit the very human ratings being scored. They are optimistic in-sample mathematical bounds for this particular binary assignment and credit rule, not achievable model performance, a human reliability ceiling, a population estimate, or confirmation that the CWR leaf and human dimension measure the same thing. The observed near-constant causal-chain judgments therefore do not exhaust what a binary split could express on this small panel; the analysis cannot explain why those judgments occurred or establish a better classifier. No new model judgments or human labels were made.

Run `python binary_oracle.py <private-study-directory>` to reproduce `binary-oracle-v1.json` from the pinned private freeze, prior analysis and source. It reads selected ratings and passage bytes in memory but outputs aggregate values only; no assignments, passage text, individual ratings or group IDs are emitted.

## Within-passage reviewer agreement

Each of the 25 selected passages has five source-labeled human reviews. For each dimension we compared the ten unordered pairs of reviews **of the same passage**: 250 reviewer-pair slots, not independent people or observations. Exact agreement uses the nine half-point categories; mean absolute difference is in points on the 1–5 scale. Fleiss' kappa corrects exact agreement using pooled marginal category frequencies.

| Dimension | Exact agreement | Mean absolute difference | Nominal kappa |
| --- | ---: | ---: | ---: |
| Grammar | 0.212 | 0.868 | -0.034 |
| Coherence | 0.208 | 1.032 | 0.009 |
| Language use | 0.204 | 0.868 | 0.017 |
| Engagement | 0.116 | 1.272 | -0.040 |
| Vocabulary | 0.176 | 0.952 | 0.013 |
| Overall | 0.188 | 0.956 | 0.020 |

The aggregate also gives linear-distance weighted agreement, a corresponding pooled-marginal chance correction, and percentile intervals from all 3,125 resamples of the five prompt groups. Five clusters make these intervals unstable. The exact-category kappa is affected by the rating distribution and treats a half-point disagreement like a four-point disagreement; the distance-weighted results answer a different question. Neither statistic is a human performance ceiling, and neither is directly comparable to the earlier within-prompt model ranking credit. The source reports human reviews, but reviewer identities, independence, qualifications and presentation were not independently authenticated; labels are linked only within each passage here. Overall incorporates other dimensions. The [dataset card](https://huggingface.co/datasets/sigma-ai-research/creative_writing) describes the rating scale and multiple human reviews.

Run `python interreviewer_agreement.py <private-study-directory>` to reproduce `interreviewer-agreement-v1.json` from the pinned private source, freeze and prior analysis. It reads selected ratings and passage bytes in memory but outputs aggregate results only.

## Reviewer-linkage sensitivity

The original pairwise reference uses matching source reviewer labels across passages. The [source card](https://huggingface.co/datasets/sigma-ai-research/creative_writing) describes multiple reviews but, in the documentation inspected, does not establish that each reviewer label is a stable person identifier across passages. We therefore recomputed the original results and compared them with every cross-passage combination of the five reviews, which does not require that identity assumption. The matched-label method uses 250 reviewer/passage-pair slots; the all-cross method uses 1,250 combinations of those same ratings, **not** 1,250 independent observations.

| Dimension | Matched-label CWR / direct | All-cross CWR / direct |
| --- | ---: | ---: |
| Grammar | 0.536 / 0.614 | 0.536 / 0.616 |
| Coherence | 0.512 / 0.626 | 0.508 / 0.600 |
| Language use | 0.434 / 0.540 | 0.441 / 0.541 |
| Engagement | 0.488 / 0.538 | 0.480 / 0.532 |

Both use the original half-credit tie rule and equally weighted prompt groups. The all-cross result includes label-matched combinations and has a different estimand; it is not a correction proving the matching labels wrong. The aggregate additionally compares passage mean ratings, a third estimand rather than independent consensus. These post-hoc development sensitivities retain the small clustered sample, construct mismatch, source-provenance and exposure limitations. The retrospective binary oracle above remains conditional on the original matched-label analysis.

Run `python reviewer_linkage_sensitivity.py <private-study-directory>` to reproduce `reviewer-linkage-sensitivity-v1.json` from the pinned private source, freeze and prior analysis; it reads selected ratings and passage bytes in memory but emits only aggregates.
