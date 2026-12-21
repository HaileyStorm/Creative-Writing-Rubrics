# Sentence imageability: direct judgment versus selective ablation

On 44 matched literal and metaphorical sentences from 22 Cardillo et al.
source pairs, selective ablation earned slightly higher reader-mean ordering
credit than direct visual-imageability judgment, but the difference was small
and the pre-specified exploratory screen failed. Ablation scored `0.6516`
versus `0.6383` for direct judgment and `0.4899` for word count on 940 strict
reader-mean pairs. The overall ablation-minus-direct difference was `+0.0133`,
below the required `+0.05`, and ablation fell slightly below direct in the
motion-metaphor cell. This is a sentence-level development diagnostic, not an
editorial recommendation, an entire-poem result, or a change to canonical CWR
scoring.

The study used 22 literal/metaphor pairs (12 auditory-base and 10 motion-base
pairs, 44 sentences total) from the publisher supplementary workbook. The
original 24-pair input-only reserve excluded two example pairs that had been
displayed in a public article search before dispatch. Both arms used the same
sentence, 1-7 visual-imageability scale, quote and explanation fields,
current-account Sol/high settings, tools disabled, and one attempt per arm and
item. Direct judgment identified what the quoted phrase made visible. The
ablation arm additionally proposed a neutral substitute preserving meaning and
identified visual detail lost, if any. Whitespace word count was offline.
Predictions were receipt-replayed and frozen before the selected published
imageability means were opened. A single controller qualitative review of the
44 accepted ablation explanations was completed blind to those means, before
projection.

## Results

All 44 items had both arms and a reader mean. There were 940 strict reader-mean
pairs and 6 human ties among the 946 overall pairs. Ordering credit awards 1 for
agreement, 0.5 for a model tie and 0 for reversal; reader ties are excluded.

| Method | Agree | Model tie | Reverse | Ordering credit |
| --- | ---: | ---: | ---: | ---: |
| Selective ablation | 480 | 265 | 195 | 0.6516 |
| Direct judgment | 477 | 246 | 217 | 0.6383 |
| Word count | 249 | 423 | 268 | 0.4899 |

Ablation-minus-direct was `+0.0133`; ablation-minus-words was `+0.1617`; and
direct-minus-words was `+0.1484`. A 10,000-draw joint bootstrap resampling the
22 source pairs with replacement (seed 20261217) gave a conditional 95%
percentile interval of `[-0.0255, +0.0510]` for ablation minus direct, with all
10,000 draws valid. The interval includes zero.

Within-form and within-form-by-modality sensitivities were:

| Slice | Items | Strict pairs | Ablation | Direct | Words | Ablation - direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Literal | 22 | 229 | 0.7118 | 0.7031 | 0.5459 | +0.0087 |
| Metaphor | 22 | 228 | 0.6623 | 0.6250 | 0.4145 | +0.0373 |
| Auditory, literal | 12 | 65 | 0.7231 | 0.6538 | 0.4154 | +0.0692 |
| Auditory, metaphor | 12 | 65 | 0.7462 | 0.6538 | 0.3923 | +0.0923 |
| Motion, literal | 10 | 44 | 0.6023 | 0.6023 | 0.6818 | 0.0000 |
| Motion, metaphor | 10 | 45 | 0.6000 | 0.6222 | 0.3889 | -0.0222 |

The pre-specified screen required at least 40 common items, 100 overall strict
pairs, 20 strict pairs within each form, at least one strict pair in every
form-by-modality cell, ablation at least `+0.05` above direct overall, and
ablation not below direct in either form or in any cell. The sample-size
requirements were met, but the overall `+0.05` requirement and the
non-negative motion-metaphor requirement both failed. The screen therefore
returned `fail`.

For the 22 matched source pairs, human reader means ranked the literal sentence
above its metaphor in all 22 pairs. The models captured some of that direction
but tied frequently: ablation chose the literal higher in 7 pairs, the metaphor
higher in 2 and tied in 13 (credit `0.6136`); direct chose literal higher in 8,
metaphor higher in 2 and tied in 12 (`0.6364`); word count chose literal higher
in 4, metaphor higher in 3 and tied in 15 (`0.5227`). Ablation-minus-direct on
these matched pairs was `-0.0227`, with a 22-pair bootstrap interval of
`[-0.1136, +0.0682]`. The mean reader metaphor-minus-literal difference was
`-1.6701`, versus `-0.3636` for both ablation and direct and `-0.0455` for word
count.

Form-by-modality mean imageability illustrates the same compression relative to
readers:

| Modality | Form | n | Reader mean | Direct mean | Ablation mean | Word-count mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Auditory | Literal | 12 | 5.542 | 5.000 | 4.667 | 5.750 |
| Auditory | Metaphor | 12 | 4.059 | 4.500 | 4.250 | 5.667 |
| Motion | Literal | 10 | 6.120 | 6.100 | 6.000 | 6.000 |
| Motion | Metaphor | 10 | 4.225 | 5.900 | 5.700 | 6.000 |

## Qualitative review and limits

The blind single-reviewer qualitative review classified the 44 accepted
ablation explanations as 19 supported faithful substitutes with supported
visual loss, 21 faithful substitutes with no established visual loss, 4
explicit no-faithful-substitute responses, 0 unsupported and 0 uncertain. The
review was not independent human validation, and no numeric prediction was
excluded on the basis of this review. Ablation explanations averaged 33.1
whitespace words (median 32.0, range 21-45) and 225.0 characters; direct
explanations averaged 17.7 words (median 18.0, range 10-23) and 112.8
characters.

The reference values are published sentence means, not individual reader
observations; the number, identity and sharing of raters are unknown. The
original stimuli were selected in the source study, two pairs were excluded as
publicly exposed examples, and other historical or model exposure is possible.
Changing the surface form of a sentence is not the same task as editing a poem,
and ordering credit ignores magnitude and excludes human ties. No weights were
fitted, no entire-poem validation is claimed, and no canonical score or default
was changed.

[Aggregate](aggregate.json) (SHA-256
`a119deac009107f2c4102d540eafbe9f43904efecbc057ee38cf0cb20260ce95`) contains
aggregate counts, hashes, group means, interval estimates, qualitative-review
counts and limitations only. No sentence text, item identifiers, individual
reader means, prompts or receipts are included. Reproduction requires the
retained private workbook copy and frozen study inputs, which are not published.
