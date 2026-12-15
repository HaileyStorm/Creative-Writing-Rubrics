# Poetry imagery: matched comparison

The six-question CWR image-and-language diagnostic saturated on this small matched set: **23 of 24 poems** in the strict-reference comparison received its maximum score. A new two-poem judge did not meet the prespecified improvement screen. This is a narrow exploratory result, not a validation of the full rubric or a reason to promote a new scoring method.

The study planned 28 poems in 14 source-type/block pairs. For each poem, a current-account Sol/high judge produced a direct 1–7 vividness score and a six-question CWR diagnostic, using the original image-domain definitions and weights in a smaller batch. For each pair, a separate judge compared vividness in both display orders, supplying quotations and comparative reasoning. The [source imagery question and study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12675506/) concern reader-perceived imagery; CWR's image-and-language domain also covers diction and figurative language. These are different methods and not identical constructs.

The original run stopped on a capacity failure after one pair. Its failed request remains held and was not resent. A later serial continuation completed the other 12 untouched pairs; all 72 continuation receipts were replayed. Overall, **78 of 84 planned operations** were admitted, covering 13 of 14 pairs and 26 poems. One reference-mean tie leaves **12 strict matched pairs** for alignment, with 47–51 valid source ratings per poem. Reader means determine the reference order; these are not direct human pairwise votes.

| Method | Mean agreement credit | Tied predictions |
| --- | ---: | ---: |
| CWR image-and-language diagnostic | 0.5417 | 11 of 12 pairs |
| Individual direct vividness | 0.3750 | 3 of 12 pairs |
| Pairwise judge, average of both orders | 0.4167 | 0 of 24 presentations |

For each strict-reference pair, agreement earns one, a model tie one half, and disagreement zero. The pairwise judge selected the same poem in both presentation orders on all 12 pairs; each order had credit 5/12. Its difference from CWR was **−0.1250**, and from individual direct **+0.0417**. The prereference screen required a difference of at least +0.10 against both comparators on at least ten pairs; it was **not met**. Pairwise preference has no scalar floor or ceiling.

| Matched scalar scores, 24 poems | Distinct scores | Exact / near floor | Exact / near ceiling |
| --- | ---: | ---: | ---: |
| CWR, 0–100 | 2 | 0 / 0 | 23 / 23 |
| Direct vividness, 1–7 | 4 | 0 / 0 | 0 / 0 |
| Reader mean, 1–7 | 24 | 0 / 0 | 0 / 0 |

Near endpoints use the inclusive outer 10% of each stated range. A fixed-seed 10,000-draw paired-poem-pair bootstrap gives descriptive intervals of **−0.417 to +0.167** for pairwise minus CWR and **−0.167 to +0.250** for pairwise minus individual direct. Reader means are held fixed, and readers rated multiple poems; the bootstrap does not quantify reader-sampling or population uncertainty.

The original selection and analysis rule were fixed before the imagery means were opened. The first completed pair's means were then opened before collection of the remaining 12 pairs. The continuation retained the original planned pair order and excluded the entire failed pair, but this is not a pristine blinded holdout. Source examples and some other ratings had prior exposure; individual display and other history remain uncertain. Poems and readers are not a representative sample, and a tied CWR score can earn half credit without discriminating between poems. A paired prompt also changes evidence and reasoning requirements, so this study cannot attribute its outcome to pairwise framing alone.

## Post-hoc confidence projection

We also applied the existing confidence projection to the same saved six-question judgments, after the reader values and main result were known. For assessed leaves, it averages YES confidence and one minus NO confidence using the original leaf weights. This is a heuristic: self-reported confidence is not established as a calibrated probability.

On the same 12 strict pairs, the projection earned **0.5000** agreement credit, compared with **0.5417** for canonical CWR, **0.3750** for individual direct and **0.4167** for the pairwise judge. It resolved all 11 canonical ties, agreeing with reader order on five and disagreeing on six; the single originally strict canonical ordering stayed unchanged. Across the 24 matched poems, the projection had 23 distinct scores and no exact endpoints, but 19 scores remained in the top 10% of its 0–1 scale. Thus it increased discrimination without improving agreement on this sample. The descriptive paired-pair bootstrap interval for projection minus canonical was −0.292 to +0.250; reader means remain fixed. This outcome-selected analysis is not a prospective confirmation or a change to the rubric.

[`confidence-posthoc-v1.json`](confidence-posthoc-v1.json) contains aggregate results. With the separately retained private study root, `python -B confidence_posthoc.py --study-root PATH` reproduces it; `python -B confidence_recount.py --study-root PATH` separately recounts the pair outcomes. The independent recount does not reproduce the bootstrap.

[`aggregate-v1.json`](aggregate-v1.json) contains aggregate results only. [`recount.py`](recount.py) independently recomputes pair credits, tie counts and exact ceiling counts from the separately retained private frozen predictions and reference projection; it does not independently replay provider receipts or reproduce the bootstrap. With the private study root available, run `python -B recount.py --private-root PATH` and compare its output with [`recount-v1.json`](recount-v1.json). Individual poems, responses and reader ratings remain private.
