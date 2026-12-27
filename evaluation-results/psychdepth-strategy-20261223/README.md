# PsychDepth: comparisons within and across writing strategies

[Does the denominator matter?](DECISION.md) Accounting for inapplicable
questions changed 8/110 PsychDepth orders and 38/435 Dryad orders.
The small changes in reader agreement went in different directions.
The comparison includes scale endpoints and separate repeat evidence.

On the 47 pairs of stories written using the same strategy, CWR ranked stories near chance against readers' psychological-depth ratings. Adapted PDS and even word count did better. The gap was smaller when the two stories used different strategies. This is an exploratory split of existing judgments, and the uncertainty in the difference is substantial.

## When four readers favor the shorter story

**Full CWR often missed these particular distinctions.** When four readers
all rated the shorter story higher, CWR selected the longer one in 20 of
31 reader–pair slots. Adapted PDS selected it in three and tied seven.
The effect domain selected it in seven and tied two. But across all 110
distinct pairs, CWR favored the longer story just 57 times. A blanket
length penalty would address a different problem.

For each of the five readers in turn, use only the **other four** to
select pairs. Require all four composite differences to be strictly
positive or all strictly negative. Then measure agreement with the
excluded fifth reader, **not** the direction used to select the pair.
The peer comparator uses the other four readers' mean. A tie on either
side earns half. The 51 stories, five recurring readers, ten premises,
score definitions and source limitations are the same as below.

| Other four readers | Premises / pairs / slots | Fifth-reader ties | CWR | Balanced | Effect | Mechanics | Adapted PDS | Words | Peers |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All slots | 10 / 110 / 550 | 29 | .546 | .584 | .624 | .380 | .603 | .594 | .654 |
| Unanimous | 10 / 58 / 134 | 8 | .583 | .610 | .618 | .339 | .614 | .555 | .645 |
| Favor longer unanimously | 10 / 43 / 103 | 6 | .705 | .714 | .713 | .404 | .565 | .583 | .583 |
| Favor shorter unanimously | 8 / 15 / 31 | 2 | .260 | .376 | .449 | .476 | .558 | .484 | .516 |
| Not unanimous | 10 / 91 / 416 | 21 | .524 | .550 | .596 | .409 | .589 | .567 | .627 |

Each row averages eligible slots within premise, then gives each
represented premise equal weight. The rows overlap. Nineteen pairs
with all five readers in agreement contributed five unanimous slots
each. Thirty-one 4–1 splits and eight four-plus-tie pairs contributed
one each. The remaining slots from each split or tied pair are in
the nonunanimous row. This selection cannot be made from model scores
alone and the selected slots are not independent.

**How much does weighting matter?** On the shorter subset, two premises
contributed just one slot each. The PDS advantage changes size under
three ways of summarizing these same 31 slots:

| Weights | CWR | Adapted PDS | PDS − CWR [95% range] | Peers |
|---|---:|---:|---:|---:|
| Equal represented premises after selection | .260 | .558 | +.298 [.039, .583] | .516 |
| Equal selected slots | .323 | .661 | +.339 | .677 |
| Original slot weights, conditioned on selection | .279 | .698 | +.419 [−.014, .768] | .709 |

The last row weights a selected slot inversely to its premise's **original**
slot count, then renormalizes over all selected slots. Under these weights,
the shorter subset accounts for only 5.7% of the original comparison.
On all unanimous slots PDS minus CWR was +.046 [−.343, .390] under
the same rule. The shorter subset does not establish a general advantage.

This is a post-hoc diagnosis. Ranges are paired percentile intervals from
10,000 draws of represented premises with replacement (seed 20261226),
holding readers and selection fixed. They do not cover reader sampling or
subgroup search. No fresh grades, matched repeats or independent confirmation.
Run `python -B consensus.py PRIVATE_VISUAL_ROOT` for the [aggregate](consensus.json),
including same-strategy splits, ties and premise omissions. An independent
recount oriented every pair toward the longer story and reproduced all
49 method-by-subset credits under each of the three weighting rules.

## Can a score identify a relative strength?

**The character-versus-effect proxy failed.** Suppose a reader rates
story A two points above B for empathy but only one point above B for
emotion provoked. A has a relative strength in empathy. Can a judge
identify that distinction without getting credit simply for liking A
more on both dimensions?

On 110 within-premise pairs × five readers, the CWR character and
effect scores earned .483, a difference of −.017 [−.112, .060] from
always tying and −.038 [−.144, .055] from adapted PDS. Neither gap
establishes a deficit, but neither supports the [proposed use](CONTRASTS.md).

| Empathy relative to emotion | Correct / wrong | Prediction ties / also reader ties | Credit [95% range] |
|---|---:|---:|---:|
| CWR character vs effect | 167 / 188 | 5 / 0 | .483 [.388, .560] |
| Adapted PDS | 77 / 59 | 345 / 121 | .520 [.460, .575] |
| Historical GPT-4 | 132 / 130 | 155 / 57 | .479 [.384, .582] |
| Historical GPT-3.5 | 121 / 97 | 210 / 68 | .513 [.438, .581] |
| Other four readers | 123 / 184 | 103 / 50 | .441 [.355, .528] |

Readers tied on 190 of 550 comparisons. Correct and wrong require
two strict directions. Count half for a tie on either side, then
weight premises equally, so raw counts do not determine credit.
Each comparison subtracts the difference on emotion from the
difference on empathy. This assumes equal scale intervals. CWR uses
fractions of domain points, not literal empathy and emotion ratings.

**Different readers also struggled to agree.** Split the other four
readers into two pairs in all three ways. Across 1,650 overlapping
comparisons, panels agreed strictly 393 times, reversed 531 times,
tied on one side 621 times and tied on both 105 times. Against 1,080
strict focal choices, both panels were right 92 times and wrong 146
times (net −.050). These are different judges, not repeat grades.

Across all ten dimension contrasts the other readers earned .505
[.452, .559], adapted PDS .504 [.477, .532], historical GPT-4 .506
[.463, .547] and GPT-3.5 .515 [.488, .540]. This weak signal limits
what the panel can establish about specific strengths. It does not
show that the craft distinctions lack editorial value.

Run [contrasts.py](contrasts.py) with the same private root as
specificity.py for the [aggregate](contrasts.json). The same 10,000
premise and focal-reader resamples condition on peer scores. A separate
exact calculation formed within-story differences first and checked
all nine credits, tie and direction counts and both panel partitions.

## Do the dimension labels matter?

**Matching the labels barely changed agreement, even among readers.**
For each within-premise pair, compare each predicted dimension with
each reader dimension. A score that mostly tracks general appeal could
do well across the board without distinguishing empathy from engagement.
The test below asks whether the named match does better than the mean
of all mismatched cells. It does not estimate the cause of the overlap.

| Five dimensions | Named match | Other labels | Difference [95% range] | Better assignments / 119 |
|---|---:|---:|---:|---:|
| Adapted PDS | .5403 | .5377 | +.0026 [−.0103, .0173] | 31 |
| Historical GPT-4 | .5892 | .5884 | +.0009 [−.0140, .0174] | 55 |
| Historical GPT-3.5 | .5854 | .5835 | +.0019 [−.0065, .0101] | 35 |
| Other four readers | .5872 | .5885 | −.0013 [−.0235, .0188] | 69 |

For CWR, test a narrower proxy: character for empathy and effect for
emotion provoked. Character earned .5550 on empathy and .5540 on
emotion. Effect earned .5973 and .5620 respectively. The proposed
match earned .5585 versus .5757 swapped, a difference of −.0172
[−.0747, .0233]. On the same two dimensions the other readers earned
.5845 versus .5933 swapped, a difference of −.0088 [−.0263, .0073].
These are not literal equivalences between CWR and reader constructs.

This weakens the case for tuning separate domain weights to these
labels. Even the reader comparison shows no clear advantage for matching
names. It does **not** show the dimensions are interchangeable or justify
dropping diagnostic questions. There are no matched repeat grades here;
the two historical methods average three different persona instructions.

Each matrix cell uses 110 pairs × five readers, half credit for either
tie and equal premise weights. Peer predictions use the other four
readers' mean on each dimension, excluding the focal reader. Resample
premises and focal readers jointly 10,000 times (seed 20261223), keeping
their peer predictions fixed. The final column counts strictly better
one-to-one assignments, including those retaining some original labels;
one peer alternative tied. These counts are descriptive, not p-values.
No assignment was selected. The intervals are exploratory on opened data.

Run `python -B specificity.py VISUAL_ROOT` for the [matrices](specificity.json).
Rows predict columns in order: authenticity, empathy, engagement, emotion
provoked, narrative complexity. Two-column matrices use empathy and emotion.
A separate exact recount checked every cell; all 15 named PDS credits
matched the [earlier comparison](../hbq-psychdepth-author-pds-20261214/README.md).

## Does focusing on psychological depth help?

[Transfer to HANNA](../hbq-multisample-human-direction-v1/README.md#does-the-psychdepth-score-transfer)
found no consistent broader benefit over five gradings per story. On
the later five stories both focused rules tied 30 of 50 comparisons
and reversed all 20 remaining reader orders. Neither that panel nor
the three P2 repeats supplies matched repeated PDS and CWR judgments
on the 51 PsychDepth stories. Historical personas vary instructions.

A focused score corrected some strict rankings but still trailed word
count, adapted PDS and the existing effect domain. Requiring strength in
every area created a new floor: **27 of 51 stories scored zero**.

| Within-premise pairs | CWR | Balanced (ties) | Weakest (ties) | Effect | PDS | Words | Balanced − CWR [95% range] |
|---|---:|---:|---:|---:|---:|---:|---:|
| All 110 | .5457 | .5837 (8) | .5563 (48) | .6240 | .6030 | .5943 | +.0380 [−.0613, .1263] |
| Same strategy, 47 | .5057 | .5747 (6) | .5432 (24) | .6122 | .6207 | .6370 | +.0690 [−.0217, .1600] |

We reused four questions per area from the full assessment:

| Area | Question suffixes | YES / NO / not applicable |
|---|---|---:|
| Characterization | dimensionality, behavior, motives, contradiction | 127 / 71 / 6 |
| Theme and subtext | subtext, development, counterpoint, open_questions | 36 / 133 / 35 |
| Emotional and intellectual effect | intended_effect, earned_emotion, modulation, aftermath | 52 / 152 / 0 |

Each area scores YES divided by YES plus NO. All three were assessable
for every story. Balanced averages those fractions; weakest takes their
minimum. Neither applies overall penalties. Balanced produced 14 distinct
values, no exact endpoints and four scores in the bottom tenth. Weakest
produced four values with none near ceiling. The target combines five
reader dimensions; these three areas are a hypothesis about relevant
craft, not a reproduction of that instrument.

On all pairs, strict reversals contributed +.0247 of the balanced gain
and new ties +.0133. For weakest, strict reversals **lost** .0133 and
ties added .0240. Keep both out of production: the balanced advantage
over CWR is uncertain, the comparator gaps remain, and no matched
repeat grades establish stability. The same-strategy subset overlaps
the full exposed panel; it is not confirmation.

[Aggregate and paired intervals](facets.json) · [Reproducer](facets.py).
Run `python -B facets.py VISUAL_ROOT` with the same private inputs and
resampling design described below. A separate integer recount from raw
verdicts matched all twelve method-by-split credits and tie counts.

## Can one changed answer erase the apparent advantage?

No single YES↔NO change anywhere in either exposed panel dropped either
focused rule below the **unchanged** full-score reference. This is a local
stress test, not a confidence interval or a simulation of a new grade.
The full score also uses those leaves; it was held fixed deliberately.

A second rule pools all assessed answers from the same 12 questions,
giving each answer equal weight instead of giving each area one third.
It gives less influence to an area with few assessed questions. On Dryad,
one answer could move the balanced score by up to 33.33 points and the
pooled score by 12.50. On PsychDepth the maxima were 11.11 and 10.00.

| Outcome | Full | Balanced [single-change range] | Pooled [single-change range] | Pooled − full [95% bootstrap] |
|---|---:|---:|---:|---:|
| PsychDepth pair credit | .5457 | .5837 [.5503, .6103] | .6083 [.5917, .6367] | +.0627 [−.0273, .1527] |
| Dryad well-written rho | .3419 | .3957 [.3532, .4255] | .3827 [.3658, .4133] | +.0408 [−.1951, .2778] |
| Dryad enjoyment rho | .3773 | .4259 [.3861, .4589] | .4143 [.3934, .4461] | +.0371 [−.1873, .2564] |

Pooling tied 12/110 PsychDepth pairs versus eight for balanced. It beat
adapted PDS by .0053 [−.1053, .1300] and words by .0140 [−.0417, .0720]
but trailed effect by .0157 [−.0947, .0380]. Neither focused rule hit a
PsychDepth endpoint. On Dryad, pooling tied 13/435 pairs versus 17, with
the same two ceilings and no floors. Its observed drift on the separate
[three-story repeat](../hbq-p2-repeatability-pooled-20261115/README.md#do-the-focused-depth-scores-repeat)
was slightly larger, not smaller. Do not promote a rule from these results.

Each range enumerates one change at a time across 571 assessed PsychDepth
slots or 335 Dryad slots, leaving applicability fixed. We also verified
the extrema by flipping each binary value and rebuilding the score.
Bootstrap intervals use 10,000 paired draws: crossed premises and readers
here, stories with fixed reader means on [Dryad](../hbq-dryad-sol-dev30-development-20261023/README.md).
They do not measure uncertainty from changing judges or answer patterns.
[Aggregate](one-change.json) · `python -B one_change.py VISUAL_ROOT REPLAY_JSON RETAINED_ROOT`
uses both reports' private inputs.

## Would a vote across scoring domains do better?

**The apparent gain came entirely from ties.** Across 110 pairs the nine
domains gave a net vote for the same story as CWR 88 times, reversed it 11
times and tied 11 times. On the original equal-premise scale, changing strict
orders to ties added .0277 credit. Reversing orders **lost** .0013. A vote
can avoid a wrong decision without identifying the better story.

| Within-premise pairs | Pairs | Vote ties | CWR | Domain vote | Adapted PDS | Words | Vote − CWR [95% interval] |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 110 | 11 | .5457 | .5720 | .6030 | .5943 | +.0263 [−.0293, +.0797] |
| Same strategy | 47 | 5 | .5057 | .5348 | .6207 | .6370 | +.0291 [−.0350, +.0942] |
| Different strategies | 63 | 6 | .5782 | .6015 | .5943 | .5798 | +.0233 [−.0439, +.0945] |
| Vote stays strict after dropping any one domain | 81 | 0 | .6002 | .5882 | .5957 | .6097 | −.0120 [−.0612, +.0343] |

We compared each domain's observed points divided by nominal points, counting
one vote for the higher value and none for equality. The sign of the sum
determines the pair order. This ignores magnitudes, unequal nominal weights
and overall penalties. It reuses the recorded applicability decisions.
In 97 pairs at least one domain favored each story. In only 13 did one
story match or beat the other in every domain. The last row checks stability
of the vote on a selected subset; it does not recompute a reduced CWR score.

The vote also cannot be represented exactly by a single score on these
stories. None of 92 strictly ordered triples had a cycle, but eight of
the remaining 37 triples contained incompatible ties. For example, if A
ties B, they must have the same relation to C on a scalar scale. An
independent check of all orderings of every triple and an exact fractional
recount of both gain components confirmed the result.

This is an exploratory diagnostic on the exposed panel, not a new scoring
rule. The intervals use the same crossed reader and premise draws described
below. Gain components preserve every original premise denominator, including
zero contributions. They are not differences of means computed only on
reversals. [Aggregate](domain-votes.json) · [Reproducer](domain_votes.py).
Run `python -B domain_votes.py VISUAL_ROOT NEW_OUTPUT.json` from this directory
with the retained inputs used below.

## Matched reader agreement

All comparisons use stories based on the same premise. The source labels are `plan_write` and `writer_profile`. Both strategies appear across five generators. All 51 selected stories are model-generated. Reader targets average authenticity, empathy, engagement, emotion provoked and narrative complexity for each of five recurring readers, excluding human likeness. For each reader and story pair, matching directions receive 1, opposite directions 0 and a tie on either side ½. These are derived orderings, not direct preference votes. Each premise receives equal weight after averaging over its available pairs and readers. Each split contains all ten premises.

| Pairs | Stories | Pairs / reader slots | Reader ties | CWR | Adapted PDS | Effect | Mechanics | Words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 51 | 110 / 550 | 29 | .5457 | .6030 | .6240 | .3800 | .5943 |
| Same strategy | 49 | 47 / 235 | 12 | .5057 | .6207 | .6122 | .3717 | .6370 |
| Different strategies | 51 | 63 / 315 | 17 | .5782 | .5943 | .6336 | .3901 | .5798 |
| Same strategy, different generators | 49 | 46 / 230 | 12 | .5089 | .6194 | .6164 | .3672 | .6400 |
| Different strategies, different generators | 51 | 57 / 285 | 17 | .5708 | .5917 | .6314 | .3761 | .5707 |

The last two rows exclude seven same-generator pairs; only one of those also shares a strategy. These data cannot isolate a strategy effect at fixed generator. The first row cannot generally be reconstructed by averaging split credits with global pair counts, because the pair mix varies by premise.

The canonical score and word count tied on no pairs. PDS tied on 11 same-strategy and 20 different-strategy pairs. Effect tied on 7 and 9 respectively, mechanics on 7 and 8. A metadata-only check that always prefers writer-profile stories scored .5276 across strategies; it ties by definition within strategy. It is not a quality measure.

## How much larger is the gap within strategy?

| Comparator minus CWR | Same strategy | Different strategies | Difference of gaps, 95% interval |
|---|---:|---:|---:|
| Adapted PDS | +.1150 | +.0162 | +.0988 [−.0386, +.2626] |
| Word count | +.1313 | +.0017 | +.1297 [−.0410, +.3183] |
| CWR effect domain | +.1065 | +.0554 | +.0511 [−.1368, +.1874] |

The same-strategy PDS advantage stays positive when omitting any one premise (+.0833 to +.1481), but its joint premise/reader interval is −.0357 to +.2457. Omitting same-generator pairs leaves a difference of PDS gaps of +.0896 [−.0568, +.2634]. The direction is consistent in these sensitivities; the magnitude and even the population sign remain uncertain.

Effect and mechanics are observed domain points divided by nominal points from the original full assessment. They omit overall penalties and can differ in applicability. Their separation suggests that an overall craft score can hide information relevant to readers' experience. Mechanics by itself is a poor proxy for psychological depth; this does not demonstrate that removing mechanics improves general writing assessment. The effect domain also trails length on the same-strategy subset. A future comparison should match strategy and account for length before interpreting a difference as psychological insight.

## Matching strategy and length together

Balanced looks more promising when the stories are close in length.
On the **12 closest qualifying pairs** it beat word count by .2875
[.0625, .5625]. Widening the window to 20% cut that lead to .1315
[−.0407, .3241]. Neither window established an advantage over full CWR.
Without a length restriction, balanced trailed words on the 47 same-strategy
pairs (.5747 vs .6370). Which stories qualify matters.

| Predictor | Within 10%: credit (tied slots / 60) | Within 20%: credit (tied slots / 110) |
|---|---:|---:|
| Balanced | .7250 (5) | .6352 (20) |
| Full CWR | .5375 (0) | .5000 (0) |
| Effect | .6125 (10) | .5796 (20) |
| Adapted PDS | .5563 (20) | .5704 (30) |
| Word count | .4375 (0) | .5037 (0) |
| Other four readers | .7083 (1) | .6537 (3) |

Balanced minus full CWR was +.1875 [−.0125, .4375] and +.1352
[−.0389, .3111]. Omitting one premise at a time kept those differences
positive (.1286–.2143 and .1021–.1604). That sensitivity does not
capture variation across readers. The peer comparison uses the other
four readers' mean composite, excluding the reader being predicted.

We applied the [earlier length windows](../psychdepth-length-matched-20261217/README.md)
within premise and strategy: the count difference divided by the longer
count must be at most 10% or 20%. The smaller set spans 20 stories and
8 premises; the larger includes it and spans 31 stories, 22 pairs and
9 premises. Only one pair in each set also matches generator. The five
readers tied on 2 and 6 slots respectively. Ties on either side earn half;
average within premise, then equally across represented premises.

Run `python -B matched.py VISUAL_ROOT` for the [aggregate](matched.json).
The [analysis](matched.py) uses the crossed draws described below,
holding the peer predictions fixed when resampling target readers.
These are post-hoc subsets with overlapping stories, no matched repeat
grades and no new labels. Keep balanced experimental.

## Scope and reproduction

The [aggregate](strategy-v2.json) includes all comparator ties, paired intervals, leave-one-premise ranges and input commitments. The [analyzer](analyze.py) uses the 51-story current-runtime development subset (51/61 stories, 110/158 planned pairs, 550/790 reader slots). It checks source identities and original prediction and score hashes, decodes ratings only for the selected story IDs, and reproduces both original overall CWR and PDS composite credits. Word count uses Unicode word runs after case folding. No stories or individual ratings are distributed. From the folder containing the script, with Python and NumPy and an unused output path:

```text
python -B analyze.py --visual-root <retained-private-root> --output <new-aggregate.json>
```

Intervals are unadjusted 95% percentiles of 10,000 crossed draws of premises and reader identities with replacement (seed 20261223), sharing the same draws across comparisons and holding story sets and predictions fixed. The leave-one-premise ranges are descriptive. The panel is exposed and selected, readers recur, and story pairs overlap. Strategy, generator, length, historical presentation, encoding and prompt differences are not experimentally controlled. This analysis collected no new judgments, tests no independent cohort and changes no scoring rule.

## Can the focused scores predict the reader scale?

**Pooling the twelve answers reduced absolute error on nine of ten
held-out premises versus the training mean.** On the 1–5 scale its
mean absolute error (MAE) was .467 versus .535 for calibrated full
CWR, .500 for calibrated word count and .468 for adapted PDS. The
difference from PDS is too small and unstable to choose a winner.

| Predictor | MAE ↓ | Squared error ↓ | Premises beating / tying / losing to mean | Reader pair credit | Model ties / 110 |
|---|---:|---:|---:|---:|---:|
| Training mean | .5223 | .3741 | 0 / 10 / 0 | .5000 | 110 |
| Training median | .5267 | .3869 | 5 / 1 / 4 | .5000 | 110 |
| Full CWR | .5347 | .3961 | 4 / 1 / 5 | .5240 | 6 |
| Effect domain | .5020 | .3526 | 6 / 0 / 4 | .6240 | 16 |
| Balanced facets | .4718 | .3392 | 9 / 0 / 1 | .5837 | 8 |
| Pooled answers | .4669 | .3333 | 9 / 0 / 1 | .6083 | 12 |
| Adapted PDS | .4681 | .3360 | 8 / 0 / 2 | .6030 | 31 |
| Word count | .4996 | .3401 | 7 / 0 / 3 | .5943 | 0 |

All methods used the same 51/61 stories, ten premises and five recurring
readers. The target is the mean of five quality ratings per reader,
then averaged over readers. For each held-out premise we fitted a
separate nonnegative-slope line per predictor on the other nine,
minimizing squared error with equal weight per premise. Predictions
were clipped to 1–5. Constants use the same training weights and the
lower weighted median at a split. Errors average stories within
premise, then premises equally.

Pair credit compares the mapped scores with each reader's ordering,
averaging pairs and readers within premise, then premises. Either tie
earns half. Full CWR's slope collapsed to zero in one fold, reducing
its credit from .5457 to .5240. No other nonconstant method had a flat
fold. The effect domain ranked best by this measure but had larger
absolute errors than the focused projections. None of the mapped
predictions reached a scale endpoint.

| Pooled MAE minus comparator | Omit one premise and refit | Omit one reader and refit |
|---|---:|---:|
| Full CWR | −.095 to −.053 | −.084 to −.045 |
| Training mean | −.089 to −.043 | −.068 to −.035 |
| Training median | −.081 to −.041 | −.086 to −.036 |
| Word count | −.078 to −.009 | −.042 to −.020 |
| Adapted PDS | −.043 to +.049 | −.022 to +.010 |

These are sensitivity ranges, not confidence intervals. Each deletion
rebuilds the targets and all remaining folds. The exercise tests the
mapping, not the selection of the twelve questions on exposed data.

Fifty of 51 reader means were in [2,4); all 51 pooled predictions
fell there. For the 28 predictions below 3, mean prediction was 2.734
and mean target 2.755. For the 23 others these were 3.136 and 3.130
(using the original premise weights in each bin). Close bin averages
can coexist with large individual errors: even restricted to the 50
middle targets, pooled MAE was .450 versus .451 for PDS. Extreme
scores are not validated. Neither repeated grading on these items nor
independent confirmation follows. Do not apply the mapping as a default.

Run `python -B calibration.py VISUAL_ROOT` with the retained study
inputs. The [reproducer](calibration.py) uses the same 571 assessed
answers and reproduces the [earlier full-score check](../hbq-psychdepth-full-cwr-calibration-v1/README.md).
The [aggregate](calibration.json) gives mapped score bins, mean-target
pair points (distinct from individual-reader credit), and all deletion
ranges. A separate weighted polynomial fit matched all eight MAEs and
every paired deletion range.

## Does the calibration transfer without refitting?

**The pooled score's lower error did not transfer.** On the
[30 previously opened Dryad development stories](../hbq-dryad-sol-dev30-development-20261023/README.md),
pooled error exceeded full CWR error by .043 points for writing quality
and .190 for enjoyment. Neither paired range excludes an advantage in
the other direction. The improvement in rank correlation reported
earlier does not imply accurate scores.

We fit the same nonnegative lines on all 51 PsychDepth stories, weighting
premises equally. We clipped predictions to 1–5 and converted to Dryad's
1–9 endpoints with twice the prediction minus one. No Dryad rating set
a coefficient. The two targets are pooled means from 362 rating events;
neither asks directly about psychological depth. Equal endpoint spacing
and comparable judgments across sources are assumptions under test.

| Source of prediction | Writing MAE | Enjoyment MAE | Writing / enjoyment bias | Ties / 435 |
|---|---:|---:|---:|---:|
| PsychDepth mean | 1.103 | .911 | −.047 / +.100 | 435 |
| PsychDepth median | 1.119 | .919 | −.293 / −.146 | 435 |
| Fixed midpoint 5 | 1.103 | .921 | +.107 / +.254 | 435 |
| Word count | 1.450 | 1.223 | −1.162 / −1.015 | 6 |
| Full CWR | 1.059 | .862 | −.024 / +.123 | 0 |
| Balanced facets | 1.064 | 1.006 | +.542 / +.689 | 17 |
| Pooled answers | 1.102 | 1.052 | +.572 / +.719 | 13 |

All seven predictors covered 30/30 stories. None hit 1 or 9. Bias is
prediction minus observed mean. Full CWR was closer than pooling on
16/30 stories for writing and 18/30 for enjoyment. Balanced was closer
than pooling on 21 and 22. Pooled minus balanced MAE was +.037
[+.014, +.060] and +.047 [+.014, +.085], respectively.

### Does an overall offset explain the difference?

As a follow-up, subtract one story's score from the other's and compare
that signed gap with the reader gap. Mean absolute gap error over 435
pairs is unchanged by adding a constant to every prediction.

| Pooled minus full error | Writing | Enjoyment |
|---|---:|---:|
| Absolute scores | +.043 [−.243, +.323] | +.190 [−.090, +.457] |
| Between-story gaps | −.021 [−.304, +.245] | +.015 [−.273, +.287] |

The gap comparison has no consistent winner. Brackets are pointwise
95% percentiles of 10,000 shared story resamples with fixed fits and
reader means. Each distinct story pair gets the product of its two
multiplicities. These ranges omit training uncertainty, shared evaluators,
topic dependence and selection. The original selected-100 study's holds
and requirements are unchanged.

### Repeat drift on a different panel

Dryad lacks matched repeat grades here. On the [three P2 repeat stories](../hbq-p2-repeatability-pooled-20261115/README.md#do-the-focused-depth-scores-repeat),
the same mappings imply mean / maximum absolute changes on a 1–9 scale
of .014 / .016 for full CWR, .087 / .262 for balanced and .103 / .309
for pooled. These follow directly from the published score changes
because each line has positive slope and stays inside the endpoints
across the entire score range. All three rankings remained stable on
all three pairs. Only one story changed either focused score. These
estimates cannot establish repeatability on Dryad.

Run `python -B transport.py VISUAL_ROOT REPLAY_JSON RETAINED_ROOT` with
the calibration and Dryad transfer inputs. The [reproducer](transport.py)
and [aggregate](transport.json) use the exposed DEV panel only; intervals
are stored as point, lower, upper. No additional judgments, PDS scores
on Dryad, or independent confirmation. Keep the mapping experimental.
