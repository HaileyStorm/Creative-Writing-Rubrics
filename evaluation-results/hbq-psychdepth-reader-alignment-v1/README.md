# Reader agreement on a PsychDepth short-story panel

On the available comparisons in this fixed panel, an adapted Psychological Depth Scale (PDS) judge matched readers' within-premise ordering more often than CWR by an equal-premise average of **0.05562 agreement credits**. Missing predictions prevent a full-panel point estimate; conservative completion bounds for the difference are **-0.17457 to +0.29971**. These are missing-data bounds, not confidence intervals. The results neither establish nor rule out an advantage for either method.

## Study and comparison

The panel selected 61 model-written English stories across ten premises from the published [PsychDepth study](https://aclanthology.org/2024.emnlp-main.953/). Five selected UCLA undergraduate readers each rated the stories on five dimensions; they were informed nonexpert readers, not a random population or professional expert panel. Previously exposed premise groups were excluded, but an unmapped README example and prior semantic overlap remain unresolved. Published aggregate findings had already been exposed. This is not an unused confirmation set.

The CWR arm used a complete short-story rubric bank. The comparator used a single-request adaptation of five PDS dimensions, supplied with the same story and premise. Both were collected using Sol/high under the recorded current-account and tools-off configuration. The PDS adaptation was not a replication of the source paper's mixture-of-personas evaluator. Local receipt checks do not independently authenticate the backend or physical transmission count.

For each story pair sharing a premise and each reader, the reader's five ratings were averaged. An evaluator received one credit for the same direction as that reader, zero for the opposite direction, and half credit if either comparison tied. PDS-minus-CWR credit differences were averaged within each premise and then equally across premises.

| Quantity | Result |
| --- | ---: |
| Planned story pairs / pair-reader slots | 158 / 790 |
| Slots with both evaluators and a reader composite | 600 |
| Premises represented in available slots | 10 of 10 |
| Available-slot equal-premise PDS-minus-CWR difference | +0.05562 |
| Full-panel missing-data completion bounds | -0.17457 to +0.29971 |

CWR produced admitted scalar results for 54 stories, PDS for 53, and both for 53. Seven stories had incomplete held CWR attempts; the additional PDS absence occurs on a story with a CWR result. Missing outcomes were not imputed or replaced. The available-slot difference is conditional on the observed missingness. The completion bounds assign the missing credits their possible extremes under the planned weights.

## Secondary observations

On the same 53 stories with both results, pooled Spearman correlation with the five-reader mean was 0.09870 for CWR and 0.49010 for PDS. Their model scores correlated 0.17675 with each other. These are post-hoc pooled associations, not the within-premise primary; the same stories, readers and premises recur. On 120 same-premise pairs with both predictions, PDS tied on 34 and CWR tied on none. Different scale use and missingness make simple agreement counts insufficient to establish superiority.

On the 51 current-runtime stories, a post-hoc word-count control had reader-mean Spearman rho 0.500, compared with 0.502 for PDS and 0.081 for CWR. For 110 same-premise pairs, equal-premise reader credit was 0.594 for word count, 0.603 for PDS and 0.546 for CWR. These controls were chosen after outcomes were visible; they do not show that length caused reader preference or that any method generalizes better.

**Comparing scores.** Among 110 same-premise pairs with saved current-runtime CWR reports, the reported numerical bounds were separated for 104 pairs. Yet the existing strict comparator marked 109 pairs incomparable because their reported criterion applicability differed; it gave one directional result. The bounds are rubric sensitivity bounds, not statistical confidence intervals, and historical bounds are not guaranteed exact completion envelopes. Report-visible compatibility does not establish identical full execution context. [Aggregate](interval-pair-coverage-v2.json).

A separate post-hoc analysis of 120 pairs among the 53 matched stories compared the canonical ordering with an ordering based only on positive criteria assessed YES or NO for both stories. Their directions differed on 10 pairs. On the 568 decisive reader-pair slots, the canonical ordering earned 312 agreement credits and the shared-criteria ordering 313. This pooled diagnostic changes the criterion subset by pair, omits penalties and abstentions, and uses rounded weights; readers and premises recur. It is not the primary equal-premise estimate or evidence that either scoring method is better. [Aggregate](shared-criteria-reader-v1.json).

**Scale use.** In the 51 current-runtime CWR cases, the four holistic thresholds followed YES/NO/NO/NO in 49 cases and NO/NO/NO/NO in two: none received YES above the first threshold. In the 53 matched PDS results, engagement was 2/5 for 52 stories and narrative complexity was 1/5 for 38 and 2/5 for 15; across its five dimensions it used no 4 or 5. These are different scoring constructs and selected post-hoc cohorts. Their narrow distributions do not prove bias, incorrect judgments, a causal explanation, or superiority. [CWR threshold patterns](holistic-threshold-patterns-v1.json) and [PDS dimension distributions](dimension-saturation-v1.json) are aggregate-only.

A source-encoding concern limits interpretation. Nineteen of those 51 frozen story inputs contained C1 control characters; all 19 received a CWR cleanliness `NO`, compared with four of 32 inputs without C1 controls. This is descriptive, not a causal comparison. The frozen input matched the original field under the source's documented decoding, but the intended encoding and what readers saw are not established. Original input and judgments remain unchanged.

For a separate assessment of non-verbatim quotation repairs and score sensitivity, see the [evidence-repair report](../hbq-psychdepth-repaired-evidence-sensitivity-v1/README.md).

**Finite scorer check.** For 49 of the 51 current-runtime CWR reports, one to eight score- or status-affecting criteria were unassessed. Across 22,539 fixed-verdict NO/YES/NOT_APPLICABLE substitutions, the minimum and maximum recomputed scores matched each report's saved lower and upper bounds at reported precision. Two reports had no such unassessed criteria and were not part of that enumeration. This selected development result does not establish a general guarantee: a separate counterexample remains. Substitutions are mechanical scorer possibilities, not new judgments or confidence intervals. [Aggregate](completion-sensitivity-v1.json). With the retained private aggregates available, `completion_sensitivity_v1.py PRIVATE_INPUT_DIR NEW_OUTPUT.json` verifies their hashes and reproduces this projection without publishing case-level scores; it does not rerun the scorer or authenticate the original provider execution.

## Evidence and limits

The [primary aggregate](public-primary-v1.json) records exact fractions and denominators. [Matched-reader associations](matched-reader-association-final.json), [lexical controls](lexical-controls-v1.json), and the [encoding diagnostic](encoding-mechanics-v1.json) are aggregate-only records. They contain no story text, prompts, individual reader ratings or individual predictions.

The existing [portable primary calculator](../psychdepth-primary-portable-v1/README.md) defines the arithmetic for caller-supplied panel inputs. A local CLI run against the retained admitted panel reproduced the primary difference and completion bounds, and a separately written check reproduced the 600/790 count and primary bounds. `derive_public_primary.py` projects the retained aggregate to the public primary JSON; with the private study tree available, set `CWR_PRIVATE_STUDY` to that directory and run it from a new empty output directory. The retained per-story inputs and receipts are not included, so the public aggregate and code alone do not independently reproduce or authenticate the original observations. With the same environment variable set, `holistic_threshold_patterns_v1.py` reproduces the CWR threshold-pattern aggregate in a new empty directory; it reads saved verdicts and final checkpoint bindings, not human ratings. The PDS dimension aggregate is retained as an observed summary rather than a complete independently reproducible public dataset.

The results describe this selected panel, not an expert confirmation or general-population estimate. Shared premises, readers and stories, exposure, missing predictions, differing evaluator constructs, and potentially different effective contexts limit interpretation. The planned ladder-policy secondary was not compatibility-bound before reference opening and is unavailable. No candidate or canonical baseline is promoted by this report.
