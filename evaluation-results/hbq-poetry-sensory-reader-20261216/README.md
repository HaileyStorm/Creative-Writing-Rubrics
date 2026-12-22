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

## Post-hoc confidence projection

Using the same six saved verdicts, an exploratory projection weights YES by the judge's reported confidence and NO by one minus confidence; unassessed criteria are excluded. On the 27 poems and 351 strict reader-mean pairs above, confidence/canonical/direct/word-count ordering credits were **0.692 / 0.534 / 0.610 / 0.540**. The projection agreed on 242 pairs, tied two, and reversed 107; it produced 25 distinct values. A 4,000-draw paired poem bootstrap gives confidence-minus-canonical **[+0.022, +0.279]**, minus direct **[−0.046, +0.204]**, and minus word count **[−0.050, +0.353]**. It holds the reader means fixed and does not resample readers.

On the same 27 poems, a later post-hoc source-type sensitivity separates the
351 pairs into 169 within-type and 182 between-type comparisons. Ordering
credit for confidence/canonical/direct/word count is **0.686 / 0.538 / 0.609 /
0.544** within type and **0.698 / 0.530 / 0.610 / 0.536** between types.
The confidence signal therefore does not depend solely on between-type pairs
in this sample. The more restrictive 13 same-type-and-block pairs give **0.769 /
0.538 / 0.615 / 0.538**, respectively; this subset is too small to establish
a reliable advantage. These overlapping pairs share poems and readers; no
subgroup uncertainty interval was estimated, and source grouping does not prove
equivalent contexts or remove confounding. This is the same exposed cohort and
does not change the failed preregistered specificity screen. The fixed
[sensitivity protocol](confidence-type-protocol.md), [aggregate](confidence-type-sensitivity.json)
and [reproducer](confidence_type_sensitivity.py) require separately retained
private inputs. Reproduction reuses the original hash-pinned analyzer and plan;
the output contains aggregate counts only. No new model or reader judgment was
used.

An earlier [26-poem study](../hbq-poetry-imagery-matched-20261215/README.md) from the same source gives confidence/canonical/direct credits **0.603 / 0.483 / 0.481** across 324 strict pairs when all poems are compared. Within type these are 0.574 / 0.497 / 0.484 across 156 pairs; across types they are 0.631 / 0.470 / 0.479 across 168. On the earlier study's original 12 strict same-type-and-block pairs they are **0.500 / 0.542 / 0.375**. Its all-pair conditional poem-bootstrap intervals include zero for confidence minus canonical and direct. These overlapping pair views are not separate experiments. In the distinct [French-poetry diagnostic](../hbq-french-poetry-imagination-20261215/README.md), confidence scored **0.469**, below canonical 0.482 and direct 0.676 on 162 strict pairs; source, language, context and judge conditions differ.

All English comparisons in this report are post-hoc on an already studied source and reader population. They do not demonstrate a general improvement or support changing canonical scoring. Judge-reported confidence is not a calibrated probability. A separate [28-poem on006648 imagery follow-up](../hbq-poetry-imagery-expansion-20261221/README.md) later completed: direct vividness scored 0.565 versus 0.512 for CWR, and its pre-specified confidence secondary scored 0.5915 and met its secondary screen. Those intervals also included zero, and the follow-up remains same-source exposed development rather than independent confirmation. No additional model or reader judgments were made for the analyses in this report. [27-poem aggregate](confidence-sensitivity.json) and [reproducer](confidence_sensitivity.py); [earlier 26-poem aggregate](earlier-confidence.json) and [reproducer](earlier_confidence_all_pairs.py). Reproduction requires the separately retained private source files.

## Absolute-scale sensitivity

On the same 27 poems, a post-hoc comparison maps CWR's canonical score to 0–1 by dividing by 100, leaves the confidence projection unchanged, maps direct and reader scores by (score − 1) / 6, and includes a constant 0.5 midpoint. Mean absolute errors (lower is better) are **0.3062 canonical, 0.2366 confidence, 0.1271 direct and 0.1880 midpoint**. Both canonical and confidence values exceed the reader mean for all 27 poems; direct exceeds it for 15 and falls below it for 12.

A paired 4,000-draw poem bootstrap gives confidence-minus-canonical error [−0.0794, −0.0595], confidence-minus-direct [+0.0665, +0.1481] and confidence-minus-midpoint [−0.0009, +0.1007]. Reader means are held fixed. Mapping endpoints of different scales to the same values is a descriptive assumption; the confidence value is not a calibrated probability, and these exposed same-source results are not independent confirmation or general error estimates. No new model calls or reader ratings were made. [Aggregate](confidence-absolute.json) and [reproducer](confidence_absolute.py) require separately retained private inputs for reproduction.

A further [same-verdict sensitivity](../hbq-poetry-confidence-patterns-20261217/README.md) compares confidence in the two imagery leaves with the other four, direct vividness and length. Its intervals include zero; it uses these same exposed poems and fixed reader means.
