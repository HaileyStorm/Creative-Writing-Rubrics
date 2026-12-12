# Reader aesthetic appeal on eleven short poems

In this small development sample, CWR's poem scores had a Spearman correlation of **−0.270** with mean reader aesthetic-appeal ratings. A direct aesthetic-appeal evaluator had a correlation of **+0.387** on the same 11 poems. The contrast is descriptive: it does not establish that either evaluator is generally better.

## Study

The selected poems come from the previously opened [Poetry Assessment EEG dataset](https://doi.org/10.18112/openneuro.ds006648.v1.0.0), which reports seven-point ratings on several subjective dimensions. This analysis uses aesthetic appeal, not an expert literary-quality measure. The selected 12-poem development cohort retained 11 completed CWR/comparator pairs; the first case had a comparator failure and was excluded without replacement. Each retained poem has 47–51 valid aesthetic-appeal rating entries. Reader files recur across poems, and exact presentation and the encoding/block interpretation are not independently authenticated.

The CWR arm scored each poem with the `poetry.general` bundle. The comparator asked one Sol/high evaluator for a 1–7 aesthetic-appeal rating using an adapted structured-output instruction. It did not reproduce the human rating procedure. Both arms used the locally recorded current-account, tools-off configuration; the saved checks do not independently authenticate the provider backend or physical transmission count.

| Development statistic | CWR | Direct aesthetic-appeal evaluator |
| --- | ---: | ---: |
| Spearman with mean reader appeal; 11 poems | −0.270 | +0.387 |
| Distinct scores | 3 | 2 |
| Scores within top 10% of stated scale | 10/11 | 0/11 |
| Pair agreement with reader means; ties receive half credit | 0.436 | 0.609 |

CWR's scale is 0–100. The comparator's scale is 1–7; its top-10% rate uses the affine map `(score − 1) × 100/6`. The 55 poem pairs are dependent: they reuse the same 11 poems and readers. CWR tied on 36 pairs; the direct evaluator tied on 31. Neither scale's compression proves an incorrect judgment.

## Sensitivity and limits

A post-hoc resampling of poems and participant files yielded a comparator-minus-CWR Spearman-difference percentile range of **−0.250 to +1.379**, conditional on the 2,590 of 3,000 replicates in which both correlations were defined. At least one correlation was undefined in the other 410. This is a sensitivity description on selected, previously exposed material; it is not a prospective confirmation, a guarantee of coverage, or a reliable population confidence interval.

In a separate leave-one-poem-out sensitivity, the comparator-minus-CWR Spearman difference remained positive in all 11 deletions, ranging from **+0.284 to +0.824**. CWR's own correlation ranged from −0.406 to +0.058, so its sign changed. This addresses single-poem influence only; the crossed resampling above includes negative differences and undefined replicates. Neither analysis is a population confidence interval or independent confirmation.

For the separately reported pair-credit measure, a post-hoc leave-one-poem-out check also retained a positive direct-minus-CWR difference in all 11 deletions, ranging from **+0.089 to +0.222**. Each deletion leaves 10 poems and 45 dependent pairs. This is single-poem influence sensitivity, not a confidence interval, independent validation, or a general superiority finding.

An exploratory leave-one-poem-out absolute-error comparison maps CWR's 0–100 score to the 1–7 reader scale with a nonnegative affine fit trained on the other ten poems. In all 11 folds the fitted slope was zero, so the fitted prediction was exactly the training reader mean: both had mean absolute error **0.416** and mean squared error **0.232**. The fixed linear 0–100 to 1–7 mapping had errors **2.406** and **6.071**, respectively; the saved direct evaluator had errors **1.293** and **1.901**. This is an outcome-informed diagnostic with shared readers and eleven already-exposed poems, not evidence that CWR's score differences predict appeal after calibration. Zero slopes follow the nonnegative constraint; no inverse mapping was fitted. The failed twelfth case remains missing. The saved panel was independently checked against the prior eleven-case source records, although its original extraction process exit was unavailable.

A separate missing-case sensitivity asks how the one unavailable twelfth poem could affect the rank comparison. Allowing any real CWR score from 0–100 and reader mean from 1–7, and any integer comparator score from 1–7, the direct-minus-CWR Spearman difference ranges from **−0.119 to +1.041** over the resulting rank regions. The same hypothetical reader mean is used for both methods. This is a deliberately relaxed range, not a confidence interval or an estimate of the missing values; feasible discrete outcomes may narrow it. The rank regions are possibilities, not equally likely outcomes. The missing poem's actual result and reader reference were not opened for this analysis.

A post-hoc breakdown of the same 55 pairs helps explain the pair-credit difference. Both methods tied on 18 pairs. On 18 pairs only the direct evaluator gave an ordering; on 13 only CWR did. The direct evaluator's advantage on those one-method-ordered groups contributed 4 and 2.5 credits respectively to its 9.5-credit total advantage; three pairs where the methods ordered in opposite directions contributed the remaining 3 credits. These groups were defined after seeing the predictions, and their pairs share poems and readers. They do not establish why the methods differed or how they would perform on new poems.

A separate post-hoc casefolded type/token-ratio control had Spearman +0.270 against the reader mean, and word count had −0.034. Type/token ratio depends on length, and neither control was prospectively selected. These observations do not show a causal mechanism or validate any method.

The results depend on a small, selected and exposed sample, shared readers, missingness, differently constructed evaluators and local receipt interpretation. They support further matched studies rather than a rubric promotion. No reader, poem or model-output row is published here. The comparison of four holistic thresholds with a separate fiction cohort is [reported separately](../hbq-crossform-thresholds-v1/README.md).

## Reproduction

`summarize.py` verifies the hashes of four retained aggregate reports and projects the values used here. An optional `--leave-one-out <leave-one-poem-out-v1.json>` includes the additional sensitivity. Those aggregates and the underlying predictions and human ratings remain local, so the public files alone cannot independently reproduce the analysis or establish its provenance. Given the local files, run:

```text
python summarize.py --analysis analysis-02-blocks.json --resampling crossed-resampling-v2.json --pairs pairwise-reader-agreement-v1.json --controls lexical-controls-v1.json
```

The source dataset's listed CC0 metadata does not itself authenticate our local joins or model execution. No new human labels were created.

The pair-credit sensitivity is reproducible with `python pair_influence.py --tools-dir <private-poetry-rating-tools-directory>`. It requires the already-retained private prediction and reference aggregates; the script prints aggregate results only and does not make the private inputs public.
