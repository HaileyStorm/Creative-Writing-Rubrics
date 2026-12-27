# What does image interaction add to concrete detail?

On four previously opened poetry panels, adding the judge's confidence about image interaction to its confidence about sensory detail did not consistently improve agreement with reader ratings. The two criteria usually cite different wording. These observations support keeping the distinction for diagnosis while withholding a change to the scoring rule.

CWR asks whether a poem's central images can be apprehended concretely or through the senses, and separately whether images interact, transform or accumulate meaning. Readers rated vividness (Chaudhuri) or imagery (other panels). None of these endpoints isolates the literary effectiveness of an image. A weak relationship to those ratings is not evidence that interaction is irrelevant to craft.

## Matched ordering credit

Every method in a row uses the same poems. Reader-mean ties are excluded. Agreement earns 1, opposition 0 and a model tie ½. The canonical column is the six-question image/language score, not the full rubric. The confidence columns use the saved confidence for YES and one minus confidence for NO. The two imagery questions have equal weight; the six-question projection uses all assessed leaf weights. Unassessed answers are omitted, never counted as failures.

| Panel | Poems | Strict pairs | Canonical | Six confidence | Concrete | Interaction | Both imagery | Direct vividness | Words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Chaudhuri | 23/25 | 252 | .4702 | .5317 | .6448 | .6270 | .6488 | .7044 | .6825 |
| Porter–Machery | 10/10 | 45 | .2556 | .3111 | .4000 | .3222 | .3556 | .3667 | .4667 |
| on006648 sensory | 27/27 | 351 | .5342 | .6923 | .6197 | .6296 | .6766 | .6097 | .5399 |
| on006648 expansion | 28/28 | 377 | .5119 | .5915 | .6180 | .5438 | .6101 | .5650 | .5411 |

Two Chaudhuri poems lack an applicable concrete judgment, one also lacks an applicable interaction judgment. Requiring both makes this a stricter subset than the prior 24-poem analysis allowing either question. Chaudhuri and the expansion each exclude one tied reader pair. Both on006648 panels share the same reader pool.

| Panel | Both minus concrete, 95% interval | Both minus six confidence, 95% interval |
|---|---:|---:|
| Chaudhuri | +.0040 [−.0633, .0669] | +.1171 [.0188, .2346] |
| Porter–Machery | −.0444 [−.2683, .1250] | +.0444 [.0000, .1579] |
| on006648 sensory | +.0570 [−.0192, .1338] | −.0157 [−.1509, .1291] |
| on006648 expansion | −.0080 [−.1105, .0918] | +.0186 [−.0586, .1027] |

Chaudhuri gives the clearest example of information lost in aggregation. Dropping diction, figurative language, compression and cliché from the confidence projection improved the point estimate by .1171. Yet the two-question result still trailed direct vividness and word count, and its advantage over all six did not generalize consistently. Even on the 27 expansion poems with both questions answered YES, concrete alone scored .6143 versus .6057 for both, .5400 for interaction and .5000 for the canonical score.

## Can reweighting the same verdicts catch up?

On Chaudhuri, **no function of the six saved verdicts alone could match
word count or direct vividness** on these 25 poems. Even choosing the
better direction in hindsight for every pair of verdict patterns would
score at most .6037. On both on006648 panels the confidence projection
also beat that panel's six-verdict limit. These are sample-specific limits,
not evidence of an advantage on new poems.

| Panel (all poems) | Strict pairs | Current | Upper bounds: current value / two image verdicts / six verdicts | Six verdicts: forced ties / conflicting orders | Six confidence | Direct | Words |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chaudhuri | 299 | .4548 | .5552 / .5686 / .6037 | 119 / 59 | .5418 | .7425 | .7107 |
| Porter–Machery | 45 | .2556 | .8778 / .5778 / .8889 | 6 / 2 | .3111 | .3667 | .4667 |
| on006648 sensory | 351 | .5342 | .5342 / .5000 / .6695 | 192 / 20 | .6923 | .6097 | .5399 |
| on006648 expansion | 377 | .5119 | .5119 / .5119 / .5650 | 180 / 74 | .5915 | .5650 | .5411 |

Unlike the component comparison above, this includes the two Chaudhuri
poems without an assessed interaction score. A pattern preserves the
identity and exact verdict of every included question, including
non-applicability. Equal inputs force ties. Between two distinct inputs,
any one ordering must miss at least the less frequent reader direction.
Subtract half the forced ties and all such minority counts from the
strict pair total, then divide by that total. This allows arbitrary
remapping, even nonmonotone reversals; the current-value column is not
a calibration proposal. Exhaustive ordering of up to six groups matched
all twelve observed bounds. No reader-derived mapping is deployed.

On the expansion, 170 of 350 canonical ties could be split by retaining
all six verdicts. The other 180 require information beyond those verdicts.
Confidence resolved those 180 with 106 correct and 74 wrong. In contrast,
on Porter–Machery only seven pairs tied under the current rule: the low
credit mostly reflects wrong directions. More score levels alone cannot
fix that failure. Test graded vividness and image effectiveness separately
from aggregation; keep the canonical rule pending independent evidence.

The [aggregate](verdict-bound.json) includes 4,000 paired poem bootstrap
draws summarized as percentile ranges, recomputing the optimistic bound
in every draw. Direct minus the six-verdict bound on Chaudhuri was +.1388
[−.0664, .2324]; confidence minus that bound was +.0228 [−.1350, .1746]
on sensory and +.0265 [−.1191, .1437] on expansion. These descriptive
ranges condition on saved judgments and reader means; repeated grading
is unavailable here. Reproduce with
`python -B verdict_bound.py LIVE STUDIES > verdict-bound.json` using the
private roots below.

## Should imagery confidence break direct vividness ties?

**Do not adopt this rule.** It improved ordering on both on006648
panels but made more wrong than correct distinctions on the other two.
The question arose from [strong reader preferences on tied poems](../hbq-poetry-confidence-reader-expansion-20261223/README.md#which-distinctions-did-aggregation-lose).
Here every eligible pair counts, regardless of reader consensus.

| Panel | Poems · strict pairs | Direct | Then canonical | Then words | Then six confidence | Then two imagery confidences | Two vs direct, paired 95% range | Direct ties resolved correctly / wrongly / still tied |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chaudhuri | 23/25 · 252 | .7044 | .6726 | .7123 | .6746 | .6964 | −.0079 [−.0558, .0356] | 23 / 27 / 7 |
| Porter–Machery | 10/10 · 45 | .3667 | .3000 | .3778 | .3111 | .3333 | −.0333 [−.1375, .0625] | 2 / 5 / 0 |
| on006648 sensory | 27/27 · 351 | .6097 | .6125 | .6225 | .6695 | .6595 | +.0499 [−.0088, .1118] | 66 / 31 / 7 |
| on006648 expansion | 28/28 · 377 | .5650 | .5650 | .5531 | .5650 | .5955 | +.0305 [−.0301, .0945] | 58 / 35 / 11 |

Each column after direct tests a separate secondary key, leaving every
strict direct ranking intact. The two-question key uses concrete detail
and interaction. Both must be assessed for inclusion in **all** columns.
This excludes two Chaudhuri poems, unlike the 25-poem direct-only
analysis. A direct grade plus a rubric judgment uses more information
than direct alone. These orderings supply no new absolute scores: the
1–7 direct ratings retain zero exact floors and ceilings. The panels
have no repeat grades, so the stability of these tie-breaks is unknown.

[Results](direct-ties.json) · run `python -B direct_ties.py LIVE STUDIES`.
Intervals use the paired poem bootstrap below. A separate lexicographic
sort and pair recount reproduced all 16 credit and tie partitions.
The on006648 panels share readers and the rule was chosen after seeing
the data. No panel is independent confirmation.

## Does calibration transfer between the two on006648 panels?

Fitting a scale correction on the 27 sensory poems cut confidence MAE
on the 28 expansion poems from .2655 to .0775. Yet a **constant training
median** scored .0721. The fitted length baseline had the smallest point
error (.0703) by assigning exactly the same value to all 28 poems.
Neither low error nor eliminating ceiling scores establishes discrimination.

| Method | 27 → 28 MAE | Credit (ties / 377) | 28 → 27 MAE | Credit (ties / 351) |
|---|---:|---:|---:|---:|
| Training median | .0721 | .5000 (377) | .0640 | .5000 (351) |
| Fitted word count | .0703 | .5000 (377) | .0702 | .5399 (47) |
| Fitted canonical | .0743 | .5119 (350) | .0689 | .5342 (325) |
| Fitted confidence | .0775 | .5915 (0) | .0652 | .6923 (2) |
| Fitted direct vividness | .0715 | .5650 (104) | .0646 | .6097 (104) |

For each method separately, fit a least-squares line on the training
poems with nonnegative slope and an intercept. A negative unconstrained
slope or constant input gives the training mean. Clip test predictions
to 0–1. Reader means and direct scores use (rating − 1)/6; canonical
uses score/100. Confidence and word count retain their original inputs.
No fitted method reached either exact endpoint. On the expansion, 27/28
fitted confidence predictions landed in [.50, .75), averaging .7000
against .6618 observed there. The reverse fit put 27/27 in the same
bin, averaging .6605 against .6880. Calibration beyond that narrow
region is poorly tested.

Confidence minus median MAE was +.0054 [−.0094, .0275] forward and
+.0012 [−.0153, .0250] in reverse. Confidence minus fitted direct was
+.0060 [−.0111, .0265] and +.0006 [−.0152, .0166]. The 95% percentile
ranges use 4,000 paired draws, independently resampling training and test
poems and refitting each time. Both panels were already exposed; item IDs
and text hashes are disjoint, but the reader pool and source are shared.
Reader means and grades are fixed. No repeat grades, probability targets
or independent confirmation are available. Do not adopt the mapping.

[Transfer results and calibration bins](scale-transfer.json) ·
[Corrected raw-scale comparisons](../hbq-poetry-confidence-scoring-step-20261221/README.md#calibration).
Run `python -B scale_transfer.py LIVE STUDIES` using the roots below.
Bin means are omitted for fewer than three poems. An exact fractional
recount reproduced MAE, credit and ties for both directions.

## Evidence reuse when both judgments were YES

| Panel | Both YES | Both have exact quotes | At least one identical quote | Identical nonempty quote sets |
|---|---:|---:|---:|---:|
| Chaudhuri | 23 | 23 | 4 | 0 |
| Porter–Machery | 8 | 7 | 0 | 0 |
| on006648 sensory | 27 | 22 | 2 | 1 |
| on006648 expansion | 27 | 20 | 3 | 2 |

Equality is literal string equality within a poem, ignoring duplicate copies of the same quote. Different excerpts can refer to the same image, and one passage can support two valid judgments. A reference without an exact quote can still be valid. Neither reuse nor its absence proves evidential quality or independence.

## Does preserving more vividness levels improve ordering?

Sometimes. On Chaudhuri, converting the direct 1–7 vividness rating to
“at least 5” erased 62 correct orders and 27 reversals. Keeping the finer
distinctions gained (62 − 27)/(2 × 299) = .0585 credit. On the on006648
expansion, a cutoff of 6 erased 41 correct orders but hid 52 errors.
The extra distinctions there cost .0146. More discrimination can expose
mistakes as well as recover information.

| Panel | Poems / strict pairs | Direct credit (ties) | Best binary cutoff in hindsight | Correct lost / errors hidden | Direct − best binary [95% range] |
|---|---:|---:|---:|---:|---:|
| Chaudhuri | 25 / 299 | .7425 (60) | ≥5: .6839 | 62 / 27 | +.0585 [−.0177, .1098] |
| Porter–Machery, no framing | 10 / 45 | .3667 (7) | ≥2 or ≥7: .5000 | 13 / 25 | −.1333 [−.3572, .0000] |
| on006648 sensory | 27 / 351 | .6097 (104) | ≥6: .5912 | 45 / 32 | +.0185 [−.0672, .0490] |
| on006648 expansion | 28 / 377 | .5650 (104) | ≥6: .5796 | 41 / 52 | −.0146 [−.0843, .0234] |

All 90 direct ratings fell between 2 and 6. The two best Porter–Machery
cuts therefore **tie every pair**. Even its best nonconstant split (≥3,
.4889) fell below half credit. No ranking improvement follows from avoiding
a reversal by withholding all distinctions.

The six cutoffs recode the same direct response. They do not simulate a new
binary prompt or isolate why CWR's six other questions behaved differently.
The best cutoff uses the same reader outcomes it is evaluated against. Each
of 4,000 poem resamples per panel reselects the best cutoff on that draw;
the reported percentile ranges describe sensitivity to poem selection, not
out-of-sample performance. No draw was undefined. Reader means and judgments
remain fixed. Chaudhuri and the expansion each excluded one reader tie.
All 25 Chaudhuri poems qualify because applicability of the two CWR image
questions is not required for this comparison.

[Full partitions and 7×7 rating tables](vividness-resolution.json) ·
[Analyzer](vividness_resolution.py). Rows index the direct score of the poem
with the higher reader mean and columns the lower, both from 1 to 7. With
the retained inputs below, run
`python -B vividness_resolution.py LIVE STUDIES NEW_OUTPUT.json`.

## Do the highlighted words predict reader ratings better?

**No observed gain on any panel.** We kept only words cited by the
concreteness or image-relation question and averaged their
[Lancaster perceptual strength](../hbq-poetry-perceptual-strength-20261223/README.md).
The whole-poem lookup ranked poems better in all four comparisons, although
each paired interval includes zero. On Chaudhuri, highlights also trailed
direct vividness by .225 (95% interval −.417 to −.045). Keep the highlights
for inspection. These data do not support using their word ratings as a
replacement imagery score.

| Panel | Poems used / planned | Strict pairs | Highlights | Whole poem | Difference [95% interval] | CWR | Direct | Length |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chaudhuri | 24/25 | 275 | .498 | .542 | −.044 [−.148, .074] | .462 | .724 | .704 |
| Porter–Machery, no framing | 10/10 | 45 | .578 | .600 | −.022 [−.293, .250] | .256 | .367 | .467 |
| on006648 sensory | 27/27 | 351 | .473 | .484 | −.011 [−.050, .018] | .534 | .610 | .540 |
| on006648 expansion | 27/28 | 350 | .526 | .580 | −.054 [−.133, .015] | .514 | .561 | .524 |

Each row compares all methods on the same poems. One Chaudhuri and one
expansion poem had no usable highlighted norm score. Each of those panels
also had one tied reader pair. Strict reader pairs earn one point for a
matching order, half for a predictor tie and zero for a reversal. Highlight
scores had no ties. This retrospective comparison uses the poem bootstrap
described below, conditional on the existing means.

### Different strings often point to the same words

| Both YES | Both have located words / eligible | Share a word position | Share at least half the union |
|---|---:|---:|---:|
| Chaudhuri | 23/23 | 16 | 6 |
| Porter–Machery | 7/8 | 3 | 1 |
| on006648 sensory | 22/27 | 21 | 13 |
| on006648 expansion | 20/27 | 20 | 14 |

In the expansion, only three poems had identical quote strings in common,
yet all 20 with usable selections on both questions shared a word position.
An independent byte-offset recount reproduced both on006648 rows. Short
poems leave little room for distinct selections: in each on006648 panel
only eight poems had norm matches both inside and outside the selections.
Overlap alone cannot tell us whether the two questions measure the same thing.

The ranking uses all verdict states, while the overlap table restricts to
two YES judgments. We located 222 unique-occurrence quote entries in poem
text, skipped two ambiguous entries and 16 without a typed exact quote.
We kept complete word occurrences inside each span, counting overlapping
positions once and repeated words at different positions separately.
Of 1,452 selected occurrences, 1,293 matched the norms. The whole-poem
predictions reproduce the existing 90-poem commitments.

[Counts and contrasts](highlight-strength.json) · [Analyzer](highlight_strength.py).
With the same roots as below and the [norms CSV](https://osf.io/48wsc/), run
`python -B highlight_strength.py --live LIVE --studies STUDIES --norms NORMS.csv --output NEW.json`.

## Can direct vividness and two verdicts recover the graded reading?

**No.** On 41 poems read twice, even perfect hindsight could reproduce
at most **54 of 82** separate imagery grades from the direct 1–7 score
and the concrete-detail and image-interaction verdicts. Those three
inputs took just five distinct combinations. For each combination any
deterministic rule can match at most the count of its most frequent
grade. Summing those counts gives 26/41 on the first pass and 28/41
on repeat, or 54/82 under one common rule. No mapping was fitted.

The [specified shortcut](CAP.md) matched 21 then 24 grades. It rounded
vividness to five levels and limited the result to 1 if concrete detail
failed or 2 if interaction failed. Neither cap changed a single score
in 90 earlier readings or 82 repeated-panel readings. All 117 observations
with vividness ≥5 had two YES answers. The results below therefore
measure rounding alone; they do not test what would happen if a judge
actually identified vivid but inert imagery.

| Earlier panel | Strict pairs | Direct → shortcut credit | Ties before → after | Change [95% range] |
|---|---:|---:|---:|---:|
| Chaudhuri | 299 | .742 → .707 | 60 → 125 | −.035 [−.096, .026] |
| Porter–Machery | 45 | .367 → .333 | 7 → 12 | −.033 [−.115, .027] |
| on006648 sensory | 351 | .610 → .561 | 104 → 216 | −.048 [−.130, .034] |
| on006648 expansion | 377 | .565 → .516 | 104 → 205 | −.049 [−.126, .028] |

Each range uses 4,000 paired poem draws conditional on reader means.
No second grades or actual 0–4 readings were available on these panels.
Do not treat the shortcut as cross-source confirmation.

On the repeated panel, 111 pairs on the first reading and 95 on repeat
had identical inputs but different grades. These distinctions are not
necessarily useful: **nine of 37 poems with unchanged inputs changed
grade**. On the 779 strict reader pairs, the shortcut earned .618 then
.624 versus .644 then .640 for actual grades and .644 then .661 for
direct. It had no floor or ceiling hits, yet tied 377 pairs twice,
versus 227 for actual grades. It reversed none versus seven. Its stable
right-minus-wrong margin was .244 versus .257 for actual grades, a
difference of −.013 [−.141, .142] over 4,000 joint reader and poem draws.
The [aggregate](cap.json) also reports all 820 repeat pairs including
unrated and reader-tied comparisons, separate from reader credit.

Run [cap.py](cap.py) with the private live root and retained study root.
An independent recount enumerated every possible output grade per cell
and reproduced the agreement bounds and strict-pair transitions.

## Reproduction and limits

The [analyzer](image_components.py) verifies the pinned private predictions and references, then the saved score and verdict bytes. It checks the six verdicts against scored questions before extracting confidences and quotation sets. It does not send requests or replay the native sessions. The [aggregate](image-components-v1.json) includes source hashes, coverage, pair partitions, uncertainty, and the both-YES sensitivity. No text, quote, participant identifier or individual score is included.

From a host with the original private study and live roots, Python and NumPy, choose a new output path:

```text
python -B image_components.py --live <live-root> --studies <private-study-root> --output <new-aggregate.json>
```

The paired percentile intervals resample poems within each panel 4,000 times (seed 20261223) and weight each pair by the product of its poems' multiplicities. No draw was undefined. Intervals condition on the original reader means and judge outputs. They do not account for reader resampling, model variability, selection or multiple comparisons. The analysis is exploratory, self-reported confidence is uncalibrated, and no panel provides fresh confirmation.
