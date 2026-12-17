# Reader imagery: held-out-item development comparison

The sensory-specificity candidate **did not pass** its predeclared screen.
On 27 poems and 351 strict reader-mean pairs, its ordering credit was 0.540,
versus 0.534 for six CWR image-and-language leaves, 0.610 for a direct
vividness question, and 0.540 for word count. The screen required specificity
to exceed CWR by at least 0.05 while staying within 0.03 of direct vividness;
the observed differences were +0.006 and -0.070, respectively.

The 27 poems are held-out items from the already studied [on006648 dataset](https://github.com/nemarDatasets/on006648) and potentially
the same reader pool, rather than an independent confirmation cohort. Before
reading the selected imagery ratings, the team excluded one published paper
example from a fixed 28-poem reserve, ran separate current-account Sol/high
judgments with tools disabled, replayed all 81 native receipts, and froze
predictions. The reader reference uses 1,333 valid imagery observations from
51 behavioral participants, with 47–51 valid observations per poem. These
are shared readers and poems: the 351 pairs are dependent, not 351 independent
experiments.

| Method | Agree | Model tie | Oppose | Ordering credit | Exact / 10%-near floor | Exact / 10%-near ceiling |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CWR six-leaf image score, 0–100 | 25 | 325 | 1 | 0.534 | 0 / 0 | 26 / 26 |
| Direct vividness, 1–7 | 162 | 104 | 85 | 0.610 | 0 / 0 | 0 / 0 |
| Sensory specificity, 0–2 | 107 | 165 | 79 | 0.540 | 1 / 1 | 10 / 10 |
| Whitespace word count | 166 | 47 | 138 | 0.540 | not applicable | not applicable |

There were no reader-mean ties or missing common-case scores. On the 13
within-type-and-block pairs, specificity scored 0.538 versus direct 0.615.
The fixed-seed paired poem bootstrap gives a conditional 95% interval for
specificity minus direct of approximately -0.157 to +0.019; it resamples
poems, not readers. The prespecified 47-person EEG-membership sensitivity
gives 0.544 versus 0.609 on 350 strict pairs, but the optional exact EEG TSV
was **not reverified in this projection**; membership had been independently
checked earlier and does not imply that other behavioral responses were
invalid.

Imagery reported by readers, textual sensory specificity, and broad craft
criteria are related but different constructs. The model context and
historical reader presentation are not established as identical, earlier
source/model exposure is possible, and the candidate has only three score
levels. The result does not establish general literary quality, a causal
explanation for saturation, independent confirmation, or grounds to change
the canonical rubric. Source poems, individual predictions and reader
ratings remain private.

## Direct vividness versus length

In a post-hoc comparison on the same 351 strict reader-mean pairs, direct vividness exceeded word count by 0.0698 ordering-credit points. The two methods assigned opposite strict orders on 89 pairs: direct agreed with the reader mean on 56, and word count on 33. They shared the same strict order on 124 pairs, both tied 13, direct alone tied 91, and word count alone tied 34. These subsets are selected by the methods and reuse poems and readers.

A 4,000-draw paired poem bootstrap gives a conditional 95% interval for direct minus word count of -0.0965 to +0.2500, holding the observed reader means fixed. This small, exposed development panel does not establish a predictive advantage over length; readers were not resampled and the methods target different constructs. [Aggregate](direct-length.json) and [reproducer](direct_length.py) use the hash-bound private study directory without contacting a provider.

`aggregate.json` contains only aggregate counts and commitments.
`python project.py <private-analysis-json>` reproduces it from the
hash-pinned private analysis; this projection does not replay native receipts
or reconstruct the private source joins. The original local analysis performed
those checks.

## Agreement with individual readers

As a post-hoc sensitivity, the original 27-poem predictions were compared with each of the 51 behavioral readers separately. Among 17,901 possible reader–poem-pair slots, 1,014 lacked at least one reader rating and 5,118 were reader ties, leaving 11,769 strict slots. For a given reader and pair, the peer comparator averages only other readers who rated both poems; each such comparison has 43–50 peers. This comparator has substantially more human observations than any one model output.

| Method | Agree | Model tie | Oppose | Pooled credit | Equal-reader credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| CWR image | 741 | 10,818 | 210 | 0.5226 | 0.5231 |
| Direct vividness | 4,912 | 3,422 | 3,435 | 0.5627 | 0.5610 |
| Sensory specificity | 3,290 | 5,532 | 2,947 | 0.5146 | 0.5180 |
| Word count | 5,145 | 1,556 | 5,068 | 0.5033 | 0.5026 |
| Other-reader mean | 7,555 | 169 | 4,045 | 0.6491 | 0.6443 |

A descriptive 4,000-draw reader bootstrap for equal-reader direct-minus-CWR gives [0.0098, 0.0665]; direct-minus-other-reader mean is [−0.1173, −0.0477]. It resamples readers, not the 27 poems; the repeated readers, shared poems and overlapping peer groups make these ranges conditional on this panel, not general-population uncertainty. The peer mean is a descriptive multi-reader reference, not a human performance ceiling. The same prior exposure, possible differences in presentation, and imagery-versus-specificity construct caveats apply. No new model calls were made. [Aggregate](individual-reader-aggregate-v1.json) and [reproducer](individual_reader_comparison.py) retain no individual reader scores or poem text; reproduction requires the private original inputs.

A subsequent [crossed reader-and-poem bootstrap](../hbq-poetry-imagery-crossed-bootstrap-20261217/README.md) reweights both axes. For direct minus CWR, the same +0.0379 point estimate has a descriptive interval of [−0.0217, +0.1019], which includes zero. This remains a post-hoc same-source sensitivity.

## Why the six-leaf score saturated

A post-hoc count of the already frozen predictions shows little variation at the criterion level. Compression, concrete imagery, image relation and avoidance of cliche were each marked YES on all 27 poems; diction was YES on 26 and NO on one. Figurative language was YES on 20 and NOT_APPLICABLE on seven. Across the six criteria, the model produced three distinct state patterns and just two distinct scores; 26 of 27 scores were exactly at ceiling. Thus the near-tied ranking is visible in the underlying judgments as well as the aggregate score.

These counts describe this judge, prompt, and selected development cohort. They do not establish why the judgments saturated, how often this happens elsewhere, or the behavior of the complete poetry rubric. They use no new model calls or reader values. The [aggregate](leaf-saturation.json) and [reproducer](leaf_saturation.py) contain no individual poems, predictions or ratings; reproduction requires the hash-pinned private predictions.
