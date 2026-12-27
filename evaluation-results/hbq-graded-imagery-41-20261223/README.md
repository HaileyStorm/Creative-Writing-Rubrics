# Graded imagery on 41 reserved poems

The [graded criterion](criterion.txt) passed its prospective screen. On
40 poems with reader means, it improved ordering credit over the six-question
CWR image/language score by **12.39 percentage points** [2.56, 20.09].
It finished just half a credit point ahead of direct vividness across 779
pairs. Direct vividness estimated the rating level more accurately. Keep
the graded criterion for further testing; this does not justify a default
change or establish a reliable advantage over direct judgment or length.

The [independent source check](SOURCES.md) found 6,225 within-genre
pairs with shared readers in a separate study, but no verified mapping
to exact stimuli. POEMetric's public imagery column did not supply a
matched expert score table. The [expert–novice haiku survey](SOURCES.md#haiku-the-third-question-differs-across-studies)
measured interest where a different haiku study measured vividness.
None adds a confirmation result.

| Method | Correct / tied / reversed | Credit [95% range] | Graded minus method [95% range] | Exact / near ceiling | Mapped MAE |
|---|---:|---:|---:|---:|---:|
| Graded imagery (0–4) | 350 / 304 / 125 | .6444 [.527, .729] | — | 10 / 10 | .1883 |
| CWR six questions (0–100) | 73 / 665 / 41 | .5205 [.460, .582] | +.1239 [.026, .201] | 37 / 37 | .3075 |
| Direct vividness (1–7) | 395 / 213 / 171 | .6438 [.536, .728] | +.0006 [−.096, .080] | 0 / 0 | .1285 |
| Whitespace word count | 455 / 86 / 238 | .6393 [.500, .750] | +.0051 [−.147, .155] | — | — |
| CWR confidence projection (0–1, secondary) | 482 / 3 / 294 | .6207 [.499, .726] | +.0237 [−.083, .116] | 0 / 35 | .2464 |

All four bounded methods had zero exact or near floors. Near means
within 10% of the range, inclusive; counts use the same 40 poems.
Mean absolute error linearly maps both predictions and the reader means
to 0–1. This assumes equal spacing, a sensitivity check for ordinal grades.

## Could any weighting of the verdicts match direct vividness?

**No on these 40 rated poems, even with hindsight.** The six questions
produced only six distinct answer patterns across both readings. We
checked all 4,683 ways to rank those patterns, including ties. We even
allowed rules that reward a NO or use inapplicability as a quality cue.
Each cell below gives the best result possible for that statistic
separately. The winning rules need not agree.

| Information available | First credit | Repeat credit | Net stable |
|---|---:|---:|---:|
| Concrete imagery and image relation verdicts, best possible | .506 | .508 | .015 |
| All six verdicts, best possible | .564 | .576 | .118 |
| Actual CWR score | .521 | .534 | .068 |
| Actual direct vividness | .644 | .661 | .300 |

The imagery questions alone forced ties on 704 then 741 of 780 pairs.
All six forced 480 then 463. Even letting a rule see **both readings
at once** left 422 ties and capped credit at .588. That consumes both
passes, so there is no repeat estimate for this combined rule. First-pass
direct still led it by .056, or .039 to .089 after dropping any one
poem and recomputing the bound. Restricting each comparison to readers
who rated both poems gave .584 at best versus .647 for first-pass direct
on 771 strict pairs. Omission ranges describe sensitivity, not confidence.

This separates what aggregation lost from what the answers never
recorded. Changing weights alone cannot close this gap. Confidence,
evidence spans and new judgments contain information outside the bound.
For example, [the same two questions with confidence](#does-image-interaction-help-the-same-rankings-twice)
reached .280 net stable. That comparison does not establish an advantage
over direct or measure how effectively imagery serves a poem.

[Reproduce](verdict_bound.py) with `python -B verdict_bound.py STUDY`
using the same pinned files as the split-reader analysis.
[Aggregate bounds](verdict-bound.json) use a fixed scalar per pattern,
identical across readings for net stable. Credit gives half for a tie;
net stable counts right twice minus wrong twice, with flips and ties
worth zero. Both divide by 779 strict reader-mean pairs unless noted.
One poem lacked ratings. A separate enumeration of contiguous integer
ranks matched all maxima. This post-hoc calculation uses the answers
and references together; it supplies no fitted rule or new validation.

## Which reader distinctions are missing from the questions?

On **422 of 780 pairs** the two poems got identical six-question verdicts
within each reading. Even a different weighting of the verdicts cannot
distinguish these poems. In a random division of 51 readers into groups
of 25 and 26, expect **322.4 of those 422** to have a strict majority in
the same direction in both groups, 63.6 to have opposing majorities and
36.0 to have at least one tied group. The missing distinctions are not
confined to pairs where readers disagree.

| Pairs | Count | Expected agreement | CWR | Confidence | Graded | Direct | Longer |
|---|---:|---:|---:|---:|---:|---:|---:|
| All rated | 780 | 584.5 | .083 | .275 | .296 | .359 | .326 |
| Same verdicts in both readings | 422 | 322.4 | .000 | .267 | .330 | .370 | .564 |
| Different verdicts but tied scores twice | 244 | 175.0 | .000 | .240 | .328 | .408 | .178 |
| Strict score on at least one reading | 114 | 87.1 | .559 | .373 | .107 | .222 | −.260 |
| Same verdicts, same H/S category | 204 | 155.9 | .000 | .248 | .274 | .324 | .580 |
| Same verdicts, different categories | 218 | 166.5 | .000 | .284 | .382 | .414 | .550 |
| Same verdicts, equal word count | 48 | 32.9 | .000 | .203 | .201 | .176 | .000 |

Entries after agreement are expected right twice minus expected wrong
twice, divided by expected agreement. A flip or any model tie earns zero.
Longer is a fixed control. The last three rows are subsets of the 422;
equal length overlaps both categories. On the 422, direct was right twice
on 165.1 expected pairs and wrong twice on 45.7. Confidence resolved more
correctly (182.3) but also missed more (96.3) and flipped on 40.3.
Omitting each poem in turn gave .333–.424 for direct and .532–.639 for
length. These are sensitivity ranges, not confidence intervals.

**Implication:** test whether extra words contribute distinct, connected
sensory details. Simply rewarding length would fail on the 114 pairs
where CWR made a distinction at least once. Only 48 identical-verdict
pairs control length exactly, too few to select among these alternatives.
The reader target is imagery, not literary effectiveness.

This post-hoc check includes the reader-mean tie and excludes the
unrated poem. Count only readers who rated both poems unequally as
directional votes; others still occupy a group slot. For each pair,
[consensus.py](consensus.py) weights every possible count of votes for,
against and neutral in the smaller group by the product of the three
binomial coefficients. Summing probabilities gives expected counts
without assuming independent pairs. A separate reader-by-reader count
verified all 341 vote patterns. These are overlapping splits of one
panel, not new readers or new grades. Run `python -B consensus.py STUDY`
with the same private projections as below. [Counts and reversals](consensus.json).

## Second reading

**Do not prioritize graded imagery over direct vividness.** Graded
imagery kept fewer strict rankings (43.8% vs 69.0%, paired difference
−25.2 percentage points [−38.9, −12.8]) and drifted more. Direct made
more persistent errors as well as more persistent correct distinctions.
The [prespecified](REPEAT.md) balance of the two, graded minus direct,
was −.0436 [−.221, +.120]. Second-pass credit also fell short by .0212
[−.112, +.071]. Neither alignment contrast establishes a clear winner.

| Method | Reader credit first → repeat | Both right / wrong | Net stable [95% range] | Same order / reversed / tied twice / became tied / tie broken | Mean drift (% of range) | Exact / near ceiling first → repeat |
|---|---:|---:|---:|---:|---:|---:|
| Graded | .6444 → .6399 | 276 / 76 | .257 [.066, .400] | 359 / 10 / 231 / 137 / 83 | 6.10 | 11 / 11 → 8 / 8 |
| Direct | .6438 → .6611 | 386 / 152 | .300 [.089, .466] | 566 / 0 / 193 / 30 / 31 | 1.63 | 0 / 0 → 0 / 0 |
| CWR | .5205 → .5340 | 65 / 12 | .068 [−.013, .179] | 79 / 0 / 703 / 38 / 0 | .99 | 38 / 38 → 39 / 39 |
| CWR confidence | .6207 → .6001 | 429 / 260 | .217 [−.020, .434] | 720 / 91 / 0 / 6 / 3 | 1.35 | 0 / 36 → 0 / 35 |

Net stable = (right twice − wrong twice) / 779 strict reader pairs.
The five order counts partition **all 820 pairs**. Drift and ceilings
cover 41 poems; only graded had an exact or near floor (one on repeat).
Word count remains .6393 by construction. No grade 2 appeared in either
reading. Of 246 CWR answers, two NOs became YES and two YES answers
became inapplicable. Two poems changed answers without changing totals.
Confidence retained the most orders, yet 260 were wrong twice.

**Does length explain the result?** On 86 equal-length pairs, graded
kept 26 right and 14 wrong versus direct's 32 and 26. Where readers
preferred the shorter poem (238 pairs), graded kept 60 right and 37
wrong versus direct's 119 and 63. Where they preferred the longer poem
(455 pairs), the counts were 190 and 25 versus 235 and 63. This
[exploratory split](length.json) conditions on reader preference and
reuses poems. It cannot establish a causal length bias or isolate
literary effectiveness.

All 123 fresh sessions were distinct from the first 123. Local replay
verified both sets and matched prompts. The same model, sequence,
poems and readers limit this to within-judge repeatability. Ranges use
4,000 paired poem and reader resamples. A separate recount from ratings
verified credits, rank partitions, drift means and both stable counts.
See [aggregate estimates](repeat.json) and [length analysis](length_split.py)
(the same four arguments as the [repeat analysis](REPEAT.md)).

## Do the original readings still match the current scoring code?

**Yes for this six-question research bundle.** With the application
code at [be4aaf9](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/be4aaf9873bad8447603a72c2c0454307ae0b816),
we rebuilt the single six-question batch for each of 41 poems. The
prompt bytes and response schemas matched both readings. All 82
original responses reproduced their normalized verdicts and complete
score reports. The reader analysis used the same scores, 492 verdicts
and per-question confidences. Every batch also passed the current
optional strict import check, with zero omitted questions. No evidence
repairs were recorded or needed on replay.

The registry bytes matched. We used the original bundle with an empty
profile, the same artifact IDs and context, prompt version 2, batch
limit 12, no temperature override, selector v4 and historical floating
coverage policy. The new strict import check does not mean the original
collection used that option. Reproduction checks the saved outputs and
recorded sessions, not the current provider, model behavior, native
instructions or a full poetry score. The two original readings remain
the only trials. Order was fixed; the effect of changing it is unknown.

This distinction matters: despite matching the current scoring path,
the six questions still yielded 703 persistent ties across 820 pairs.
Code compatibility cannot turn these ties into useful discrimination.
Run [contract_replay.py](contract_replay.py) from this checkout with
the private study directory and the two live output directories in
reading order. [Aggregate and policy identifiers](contract-replay.json).

## Does repeated praise cite the same writing?

Across 41 poems and six CWR questions, 231 of 246 judgments were YES
on both readings. Only 114 of those 231 repeated the complete set of
located passages. A further 26 shared an exact span, 21 had at least
half overlap for the best pair, 16 had smaller overlap and none were
disjoint. In 54, at least one reading lacked a located artifact quote.

| Question | Both YES | Same set | Some exact, sets differ | Overlap ≥ half / smaller | Unavailable |
|---|---:|---:|---:|---:|---:|
| Concrete image | 39 | 25 | 7 | 3 / 3 | 1 |
| Image relation | 41 | 19 | 1 | 1 / 4 | 16 |
| Compression | 41 | 24 | 0 | 0 / 1 | 16 |
| Diction | 40 | 13 | 14 | 8 / 5 | 0 |
| Figurative | 31 | 15 | 2 | 3 / 1 | 10 |
| No cliché | 39 | 18 | 2 | 6 / 2 | 11 |

The [editorial report](../../docs/judging.md) now supports
`--strength-passages`. This replay uses unique literal quotes only,
compares UTF-8 byte ranges and excludes context locations. Missing
locations are not disagreements. Matching locations do not prove
matching reasons or alignment with readers. This covers all 41 inputs,
including the poem without a reader mean.

Run [strengths.py](strengths.py) with the three contract replay paths
above. A separate search for overlapping occurrences and comparison
of byte sets reproduced all six [aggregate partitions](strengths.json).

## How many poems drive the repeated mistakes?

**All 12 repeated CWR errors involved one poem.** CWR ranked it below
12 poems that readers rated lower on average. But CWR also correctly
ordered it relative to 27 others twice. Omitting it removed 12 errors and 27
successes, lowering net stable from .068 to .051. Both readings marked
concrete imagery absent on that poem; only the first also flagged
cliché. Neither an automatic score increase nor removing that question
follows from this pattern.

| Method | Right / wrong twice | Errors involving the most affected poem | Right / wrong twice without it | Net stable range omitting any one poem |
|---|---:|---:|---:|---:|
| CWR | 65 / 12 | 12 | 38 / 0 | .019 to .072 |
| Direct | 386 / 152 | 27 | 378 / 125 | .284 to .342 |
| Graded | 276 / 76 | 24 | 268 / 52 | .230 to .292 |
| Confidence | 429 / 260 | 29 | 419 / 231 | .176 to .257 |

The three alternatives most often missed on the **same other poem**.
All three repeatedly reversed the reader order on 54 common pairs,
23 involving that poem. Eight pairs were wrong twice for all four
methods. Combining methods would not supply an independent correction
on those pairs.

For the 12 CWR errors, count only people who rated both poems.
More sided against CWR than with it on 11 pairs; one split evenly.
Of 612 reader–pair slots, 260 opposed CWR, 184 agreed, 142 tied and
26 lacked a rating. These are repeated observations of 51 readers.
On direct's 152 errors, the corresponding majority counts were 141
against, 7 with and 4 tied; for graded, 68 / 5 / 3; for confidence,
241 / 17 / 2. A majority of strict choices need not match a difference
of means.

For each of 40 omissions, keep the same remaining poems across methods
and divide repeated correct minus repeated wrong by all remaining
strict reader pairs. Direct led CWR by .212 to .273, graded by .019
to .080 and confidence by .046 to .132. These are sensitivity ranges,
not confidence intervals. They hold the readers fixed. The original
paired uncertainty estimates still apply.

Run [influence.py](influence.py) with the private study directory for
[counts and ranges](influence.json). A separate matrix calculation
verified majority counts, omission ranges and shared error counts.

## How well do repeated judgments match individual readers?

Direct vividness had the highest credit of the model judgments on both
passes. **Other readers did better:** direct minus peers was −.079
[−.128, −.019] then −.073 [−.121, −.012]. This comparison favors a
panel of 43–50 people over one model judgment, not necessarily an
individual human over a model. Direct's advantage over word count was
uncertain: +.014 [−.062, .097] and +.021 [−.055, .103].

| Method | Equal-reader credit, first → second | Net stable [95% range] | Right twice / wrong twice | Reversed | Tied once / twice |
|---|---:|---:|---:|---:|---:|
| Direct vividness | .5741 → .5807 | .153 [.041, .259] | 11,124 / 7,098 | 0 | 1,936 / 5,856 |
| Graded imagery | .5676 → .5689 | .118 [.033, .209] | 7,518 / 4,431 | 264 | 6,348 / 7,453 |
| CWR six questions | .5141 → .5190 | .038 [−.006, .116] | 1,902 / 954 | 0 | 1,154 / 22,004 |
| Confidence | .5595 → .5493 | .108 [−.017, .231] | 12,924 / 10,110 | 2,706 | 274 / 0 |
| Word count | .5600 | — | — | — | — |
| Other readers | .6535 | — | — | — | — |

Graded minus CWR credit was +.053 [.008, .103] then +.050 [−.009, .109].
The net stable difference was +.080 [−.024, .183] versus CWR and
−.035 [−.118, .045] versus direct. The first-pass improvement over CWR
does not establish more reliable discrimination. CWR avoided reversals
largely by tying; confidence produced both the most repeated successes
and the most repeated errors. Keep direct as a comparator. None of these
ratings measures whether a vivid image serves the poem.

This post-hoc analysis uses the same 40 rated poems. Of 39,780 possible
reader–pair slots (51 readers × 780 pairs), 2,298 lacked a rating and
11,468 were reader ties. Counts pool the remaining 26,014 slots, so one
model reversal can count for many readers. For rates, compute credit
(half for a model tie) and net stable (right twice minus wrong twice,
divided by all strict pairs) separately per reader, then average equally.
Peer direction uses the mean rating difference among others who rated
both poems. Word count and peers are controls without repeat grades.

Ranges are paired percentiles across 4,000 joint reader and poem
resamples, recomputing peers without any copies of the focal reader.
All draws had support. These are overlapping comparisons on exposed
data, not 26,014 independent judgments or a new confirmation. Run
[individual_repeat.py](individual_repeat.py) with the four arguments
in [REPEAT.md](REPEAT.md) for the [aggregate](individual_repeat.json).

### One other reader versus a panel

**The panel advantage does not carry over to a single reader.** For
each strict focal choice, average credit over the 43–50 other readers
who rated both poems. A peer tie earns half credit. This measures
agreement with one random peer, whereas the panel orders by the mean
of their rating differences. The panel gains .101 [.057, .115] over
one peer. Direct vividness minus one peer was +.022 [−.030, .064]
then +.028 [−.022, .070]. Neither reading establishes superiority.

| Predictor | All pairs, first → repeat | Same word count, first → repeat | Same length: right twice / wrong twice / flipped / tied once / tied twice |
|---|---:|---:|---:|
| One peer | .5525 | .5369 | — |
| Remaining panel | .6535 | .6303 | — |
| Words | .5600 | .5000 | — |
| Direct | .5741 → .5807 | .5280 → .5341 | 1091 / 891 / 0 / 279 / 563 |
| Graded | .5676 → .5689 | .5353 → .5284 | 754 / 601 / 0 / 715 / 754 |
| CWR | .5141 → .5190 | .5072 → .5156 | 215 / 123 / 0 / 104 / 2382 |
| Confidence | .5595 → .5493 | .5278 → .5208 | 1247 / 1091 / 422 / 64 / 0 |

The 86 equal-word pairs span 39 poems in eight length groups. Of
4,386 slots, 255 lacked ratings and 1,307 tied for the focal reader,
leaving 2,824. Only the model rows have repeat judgments. Across
these pairs, one peer beat the all-tie word rule by .037 [.007, .083].
All four model methods had ranges spanning half credit on both passes.
Graded minus CWR net stable was +.016 [−.125, .146]. Removing length
differences leaves a detectable reader signal but no clear evidence
that the graded rubric consistently captures it. This subset changes
the mix of poems and cannot identify the causal effect of length.

Append `--peer` to the individual repeat command for the [aggregate](peer.json).
The same 4,000 draws resample all 40 rated poems and 51 readers before
restricting pairs; all copies of the focal reader are excluded. A direct
enumeration verified both single-peer estimates. These are exploratory
comparisons on the existing data, not independent validation.

## Does image interaction help the same rankings twice?

**Keep both questions for diagnosis, without changing the score.**
Averaging confidence in concrete detail and image interaction raised
net stable agreement by .101 [−.074, .243] over concrete detail alone.
It trailed direct vividness by .021 [−.191, .251 for direct minus both]
and fell below word count (.639) on the second pass. It failed the
[development screen](COMPONENTS.md).

| Signal | Credit first → repeat | Right / wrong twice | Net stable | Reversed / tied twice | Drift % | Near ceiling |
|---|---:|---:|---:|---:|---:|---:|
| Concrete | .612 → .585 | 301 / 162 | .178 | 26 / 134 | 2.05 | 37 → 37 |
| Interaction | .633 → .621 | 393 / 208 | .237 | 54 / 21 | 1.20 | 36 → 37 |
| Both imagery | .659 → .632 | 433 / 215 | .280 | 57 / 20 | 1.50 | 37 → 37 |
| Other language | .586 → .571 | 381 / 256 | .160 | 98 / 1 | 1.41 | 34 → 34 |
| Imagery minus other language | .510 → .513 | 346 / 332 | .018 | 74 / 2 | .93 | 0 → 0 |
| All six confidence | .621 → .600 | 429 / 260 | .217 | 91 / 0 | 1.35 | 36 → 35 |
| Direct vividness | .644 → .661 | 386 / 152 | .300 | 0 / 193 | 1.63 | 0 → 0 |

**Where did the gain come from?** Of 162 orders concrete detail got
wrong twice, adding interaction corrected 11 and left 133 wrong twice.
It also turned nine repeated successes into repeated errors. Among the
316 orders that had reversed or tied at least once, the combination got
149 right twice and 73 wrong twice. That accounts for 76 of the 79
additional net correct orders. Extra discrimination came with 31 more
reversals across all 820 pairs.

Other language averages diction, compression and cliché avoidance.
Subtracting this control nearly eliminated net agreement. It could
remove real shared qualities as well as general confidence tendencies.
The imagery mean's net lead over that control was .119 [−.057, .279],
and over all six .063 [−.112, .212]. Neither establishes a distinct
imagery advantage. The reader question does not measure literary function.

All five component answers were assessed on all 41 poems in each pass.
Use confidence for YES and its complement for NO. None of the five new
signals reached either endpoint or the bottom tenth; near ceiling means
the top tenth of 0–1 (−1 to 1 for the difference). Drift is mean absolute
change as a percentage of range. Order counts use all pairs; credit and
net stable use the 779 strict reader comparisons as above. Ranges jointly
resample poems and readers 4,000 times. These projections share the
same two sets of judgments. No extra calls or fresh validation.

Run [components.py](components.py) with the private study directory for
[full results](components.json). An independent decimal recount matched
all five sets of repeated correct and incorrect orders.

## Do the two imagery questions find different evidence?

**Keep the distinction for diagnosis.** On the 24 poems with usable
YES quotes for both CWR questions on both readings, the same question
selected more similar word positions across readings than the other
question did. Mean overlap was .907 for matching questions and .516
when swapped, a gap of .391 [.286, .499]. Matching won on 20 poems
and tied on four. This qualifies the [earlier overlap finding](../hbq-poetry-image-components-20261223/README.md#do-the-highlighted-words-predict-reader-ratings-better):
two questions can share words yet repeatedly highlight different spans.

| Question | Same answer / 41 | Both readings locatable | Identical positions | At least half overlap |
|---|---:|---:|---:|---:|
| Concrete imagery | 40 | 38 | 27 | 34 |
| Image relationships | 41 | 25 | 20 | 25 |
| Graded imagery | 32 | 40 | 36 | 39 |

Six of nine grade changes cited byte-identical text. One change went to
zero with no quote. Finding the same passage does not ensure agreement
on what it contributes. Direct vividness returned a number only.

For each question take the union of whole word positions inside unique
exact quotes, as in the earlier analysis. Of 113 concrete and 95
relationship YES evidence entries, 112 and 74 supplied unique quotes;
the rest lacked an exact quote. All 81 positive grades supplied unique
quotes. The final two columns count only paired locatable selections;
missing evidence is neither overlap nor disagreement.

Overlap is intersection size divided by union size. Average the two
within-poem overlaps before taking the paired difference. Unequal span
sizes alone predict a .118 mean gap for independent random word sets
of the same sizes. Rotating both second-reading selections together
through every circular word offset (including zero) preserves grouping
and predicts .124. The observed excess over rotation was .267
[.193, .347]. Both controls ignore meaning. The intervals resample
24 poems 4,000 times (seed 20261224), conditional on usable evidence.
Neither selection stability nor distinct spans establish literary
effectiveness, correct reasoning or added reader alignment.

[Counts and contrasts](evidence-repeat.json) · [Analyzer](evidence_repeat.py).
Run with the private study directory and the two verified live directories
in reading order. A separate byte-offset and integer-mask recount matched
the observed and rotated gaps. No new judgments or reader data were used.

## Does broader evidence predict stronger imagery?

**No.** The two CWR questions cited every word on 26 of 38 rated poems
on the first pass and 25 on the repeat. Ranking by the share of words
cited therefore produced another ceiling. Giving higher scores to poems
whose two questions cited more distinct passages also failed: among 275
strict reader comparisons, that rule got 56 right twice and 144 wrong
twice. Distinct quotations can still help a writer inspect a judgment.

| Rated poems | Method | Credit first → repeat | Right / wrong twice | Flips | Tied once / twice | Net stable [95%] |
|---|---|---:|---:|---:|---:|---:|
| 38 | Cited share | .443 → .469 | 70 / 84 | 93 | 282 / 173 | −.020 [−.155, .118] |
| | Cited word count | .564 → .596 | 256 / 147 | 173 | 81 / 45 | .155 [−.062, .352] |
| | CWR | .526 → .526 | 37 / 0 | 0 | 0 / 665 | .053 [.000, .155] |
| | Graded | .660 → .657 | 244 / 44 | 7 | 189 / 218 | .285 [.113, .415] |
| | Direct | .667 → .683 | 353 / 112 | 0 | 55 / 182 | .343 [.132, .499] |
| 24 | Distinct share | .298 → .384 | 56 / 144 | 64 | 11 / 0 | −.320 [−.548, −.073] |
| | CWR | .500 → .500 | 0 / 0 | 0 | 0 / 275 | .000 [.000, .000] |
| | Graded | .660 → .695 | 99 / 11 | 1 | 51 / 113 | .320 [.109, .521] |
| | Direct | .682 → .707 | 143 / 37 | 0 | 36 / 59 | .385 [.130, .583] |

On each pass take the union of word positions cited by either question
using the YES evidence rules above. Divide its size by all poem words
for cited share. For distinct share divide positions cited by only one
question by the union size. Mean absolute drift was .120 and .148 on
the respective 0–1 scales. Distinct share hit zero on four poems then
none, and one on none then one. Cited share never hit zero by design.
Paired net differences against direct were −.363 [−.561, −.123] for
cited share and −.705 [−1.054, −.276] for distinct share.

Of 41 poems, 39 had some usable citation on both passes; 38 had reader
ratings (702 strict pairs). Requiring both questions on both passes
left 24 rated poems (275 strict pairs). Each subset had one reader-mean
tie. Ordinary word count earned .654 and .620 respectively. The 24 are
a subset, not confirmation. We did not reverse the failed rule to
reward duplicate citations. Neither measure tests literary effectiveness.

Run [span_coverage.py](span_coverage.py) with the same directories as
the evidence analysis above, including the original reader file in the
study directory. The [aggregate](span-coverage.json) uses 4,000 paired
reader and poem resamples per subset, recomputing reader means. Net is
right twice minus wrong twice divided by all strict pairs. These are
post-hoc projections of existing judgments, not extra model calls.

## Is a second question worth a second call?

**No clear advantage.** With two calls per poem, averaging direct and
graded imagery gained .0167 [−.0242, +.0641] in reader credit over
averaging two direct ratings. It increased mapped error by .0164
[−.0073, +.0382]. Both ranges cross zero. Keep the simpler direct
comparison; these opened data do not justify adding a call.

| Recipe | Calls per score | Credit [95% range] | Ties / 779 | Mapped MAE | Exact / near ceiling per 41 |
|---|---:|---:|---:|---:|---:|
| Direct alone, mean performance | 1 | .6524 [.543, .736] | 213 → 210 | .1244 | 0 / 0 → 0 / 0 |
| Direct + graded, mean performance | 2 | .6714 [.562, .754] | 111 → 117 | .1407 | 0 / 8 → 0 / 6 |
| Two direct ratings averaged | 2 | .6547 [.542, .740] | 182 | .1244 | 0 / 0 |
| Two graded ratings averaged | 2 | .6560 [.546, .733] | 234 | .1769 | 6 / 6 |

The mixed score kept more strict orders than a single direct rating
(606 vs 566 of 820), but also reversed 36 vs zero. It tied 63 twice,
lost 65 distinctions and broke 50 ties. Against readers it was right
427 and wrong 159 times on both passes. Net stable gain over a single
direct rating was .0436 [−.032, .131]; mean absolute drift rose from
1.63% to 3.86% of scale range, a +2.24 point change [.20, 4.47].
No recipe reached or approached the floor.

This is an exploratory recombination, with no fitted weights or new
judgments. Map 1–7 and 0–4 linearly to 0–1 before taking each mean.
The first two rows average **metrics** from two disjoint passes. The
last two average **scores** across passes, leaving only one estimate
per poem and no second run for repeatability. Recipes share calls;
call counts do not imply equal token costs. Use the same 40 rated poems,
779 strict pairs and joint bootstrap as the repeat study. An independent
fraction-based calculation verified order counts, mapped errors and
rank reversals. [Aggregate](combined.json) · [Analysis](combine.py)
(run with the first three arguments of the repeat analysis).

## Could better ordering alone fix the rating errors?

**No for CWR and confidence on these poems.** Even assigning their
existing scores to poems in perfect reader order left more error than
direct vividness actually made, on both readings. CWR averaged about
30 points too high on a 100-point scale. Confidence distinguished many
more poems but still averaged about 25 points too high. Changing which
poems receive which scores cannot fix that difference in levels.

| Method | Observed MAE | Lowest possible MAE with those scores | Mean score minus reader mean | Lowest MAE minus observed direct [95%], first; second |
|---|---:|---:|---:|---|
| CWR | .3075 → .3133 | .3031 → .3133 | +.3015 → +.3116 | +.175 [.100, .233]; +.193 [.132, .240] |
| Confidence | .2464 → .2495 | .2437 → .2495 | +.2437 → +.2495 | +.115 [.041, .172]; +.129 [.064, .179] |
| Graded | .1883 → .1821 | .1619 → .1517 | +.0420 → +.0357 | +.033 [−.018, .080]; +.031 [−.017, .074] |
| Direct | .1285 → .1202 | .0879 → .0830 | −.0163 → −.0163 | −.041 [−.066, −.018]; −.037 [−.063, −.016] |

Graded has a different problem. Even after the best reassignment, its
error exceeds the absolute mean difference by .120 and .116. A small
average offset hides mismatches in both directions. Its disadvantage
against observed direct after reassignment is uncertain. Future tests
should distinguish a rubric grade from a predicted reader rating;
these data do not validate a conversion or a change in defaults.

For each pass on 40 rated poems, sort the mapped scores and reader
means separately and pair them from lowest to highest. Uncrossing any
two assignments cannot increase absolute error, so this gives a lower
bound with every score and tie count preserved. It uses the answers,
not a deployable predictor. A zero improvement can occur when all
predictions exceed all targets; it does not prove correct ordering.
These exploratory comparisons assume equal scale intervals, including
for confidence, which is not itself a vividness rating.

Resample 40 rated poems and 51 readers jointly 4,000 times, recomputing
means, sorted assignments and paired differences. An independent exact
calculation integrated the absolute gap between cumulative distributions
to verify all eight minima. Run [scale_gap.py](scale_gap.py) with the
private study directory for [results](scale-gap.json).

## Work per score

On the 40 rated poems, direct + graded used **11.24 seconds** of summed
turn time per score versus **7.74 seconds** for two direct ratings.
That is +3.50 s [2.99, 4.03] for an uncertain .0167 gain in reader
credit. Mean total tokens rose from 28,827 to 29,304 (+477 [456, 499]),
including 149 more output tokens [128, 171]. The mixed recipe averages
the two passes' workloads. Two direct ratings use both passes once.

| Single judgment, all 41 poems × 2 passes | Total tokens across 82 turns | Mean tokens/turn | Mean seconds | Median seconds | 90th percentile seconds |
|---|---:|---:|---:|---:|---:|
| Direct vividness | 1,181,977 | 14,414 | 3.89 | 3.79 | 4.87 |
| Graded imagery | 1,221,018 | 14,890 | 7.38 | 7.01 | 10.05 |
| CWR six questions | 1,389,626 | 16,947 | 25.30 | 25.26 | 29.75 |

On rated poems CWR took 21.44 s more per turn [20.46, 22.57] than
direct and used 2,533 more tokens [2,488, 2,586]. It also returns
diagnostic evidence; the comparison measures no revision benefit.
Intervals resample poems 4,000 times, keeping both passes and methods
together. Reader sampling does not change recorded work.

These are native turn durations and input plus output counts, including
session overhead. Cached input and reasoning are subsets. Fixed order,
cache state and service conditions limit generalization. Summed time
does not measure parallel throughput, and counts do not establish price.
All 246 distinct single-turn receipts matched the saved events and logs.
Reproduce [usage.json](usage.json) with [usage.py](usage.py):
`python -B usage.py STUDY FIRST_LIVE SECOND_LIVE` using the private
study directory and the two corresponding run directories in order.

## Which distinctions mattered?

On 665 pairs tied by CWR, the graded question recovered 286 correct
orders but introduced 93 reversals; 286 stayed tied. On 480 pairs
with identical six-question verdicts it earned .646, direct .652 and
word count .711. On the 140 pairs also tied by direct, the graded
question earned .564 and word count .754. A score can recover
information lost in aggregation without isolating imagery from length.

The 40 grades were 0, 8, 0, 22 and 10 at levels 0 through 4. The judge
never used level 2 (vivid but inert), so **vividness and active
contribution yielded identical binary decisions**. This panel cannot
tell whether the judge reliably distinguishes those constructs.

| Fixed binary cutoff | Credit | Correct orders lost | Reversals avoided |
|---|---:|---:|---:|
| ≥1 presence | .5000 | 350 | 125 |
| ≥2 vivid | .5976 | 146 | 73 |
| ≥3 active | .5976 | 146 | 73 |
| ≥4 transformative | .5866 | 133 | 43 |

The full grade's advantage over the vivid cutoff was +.0469
[−.0264, .1079]. Among 495 strict pairs where both grades were at least
2, full grades earned .574 versus direct .597 and length .667. Reader
imagery ratings are not a direct measure of literary effectiveness.

## Which new rankings survived a second reading?

All 665 first-pass CWR ties on strict reader pairs stayed tied. **480
had identical verdicts**: no scoring rule using only those six states
can separate them. On the other 185, the only difference was YES versus
NOT_APPLICABLE on figurative language. Ranking YES higher on the first
pass agreed with readers on 105 and disagreed on 80 (net .135, 95%
range −.409 to .561). This does not justify penalizing literal poems.

| First-pass answers | Method | Right twice | Wrong twice | Flipped | Tied at least once | Net [95% range] |
|---|---|---:|---:|---:|---:|---:|
| Identical (480) | Confidence | 261 | 150 | 62 | 7 | .231 [−.035, .463] |
| | Direct vividness | 235 | 84 | 0 | 161 | .315 [.090, .490] |
| | Graded imagery | 180 | 34 | 4 | 262 | .304 [.112, .454] |
| Different (185) | Confidence | 95 | 69 | 20 | 1 | .141 [−.212, .492] |
| | Direct vividness | 91 | 26 | 0 | 68 | .351 [.065, .563] |
| | Graded imagery | 56 | 10 | 3 | 116 | .249 [.048, .424] |

Net is (right twice − wrong twice) divided by **all** strict reader
pairs in the row. Confidence produced the most repeated correct orders,
but also the most repeated errors. Against direct, its paired net gaps
were −.083 [−.371, .218] and −.211 [−.629, .218]. Graded imagery gave
up many correct orders as well as errors. Neither result supports a
replacement for direct vividness.

On the 140 identical-verdict pairs also tied by first-pass direct,
confidence kept 68 correct and 57 wrong, versus 32 and 9 for graded.
Longer-first net was .507 versus .079 and .164 respectively. Length
is a deterministic control, not repeat grading. Selection forces
direct's two-pass net to zero here. The subset overlaps the 480.

This post-hoc analysis holds first-pass group membership fixed and
recomputes strict reader orders in 4,000 joint poem and reader draws.
Nine draws had no eligible different-state pair and were omitted for
that group. Pairs share poems and readers. Run [tie_repeat.py](tie_repeat.py)
with the first three repeat-analysis arguments to regenerate the
[partitions and paired ranges](tie-repeat.json).

## Can sensory strength break ties reliably?

**No.** Breaking exact grade ties by higher sensory strength removed all
ties but raised reversals from 7 to 89. The gain over graded imagery
was +.019 [−.036, .081] on the first reading and −.006 [−.071, .062]
on the second. Both readings trailed breaking ties by word count.
The [frozen development screen](ANCHORS.md) failed.

| 779 strict reader pairs | Credit first → repeat | Right / wrong twice | Flips | Tied once / twice |
|---|---:|---:|---:|---:|
| CWR | .521 → .534 | 65 / 12 | 0 | 37 / 665 |
| Graded | .644 → .640 | 276 / 76 | 7 | 193 / 227 |
| Graded then strength | .664 → .634 | 461 / 229 | 89 | 0 / 0 |
| Graded then length | .702 → .685 | 475 / 175 | 83 | 23 / 23 |
| Direct | .644 → .661 | 386 / 152 | 0 | 59 / 182 |
| Direct then strength | .656 → .671 | 501 / 246 | 32 | 0 / 0 |
| Direct then length | .702 → .723 | 531 / 200 | 20 | 9 / 19 |

Graded then strength added 32 net repeated correct orders (185 more
right and 153 more wrong). Of these, 21 came from replaying the fixed
lookup on pairs tied both times. Removing that contribution leaves
+.014 [−.053, .089] over 779 pairs. Direct then strength gained
+.022 [−.007, .058] after the same subtraction. These rules change the
order only, so grade drift, floors and ceilings remain as reported above.

On the 86 equal-length pairs, graded then strength earned .581 → .570
versus .581 → .576 unchanged. Direct then strength earned .558 → .570
versus .523 → .552. All four paired gain ranges included zero.

All 40 rated poems had matched word types. Using the [simile
control](../hauser-simile-quality-v1/README.md#do-good-comparisons-evoke-the-same-senses-as-the-source)
on the entire poem rather than just added words gave .521 [.392, .648]
alone, versus length .639 [.503, .750]. Neither lookup is a repeated
judgment. This panel was already open; the rating is imagery, not
simile quality. Run [anchor_strength.py](anchor_strength.py) with the
private study directory and [Lancaster CSV](../../docs/visual-anchor.md)
for the [aggregate](anchor-strength.json). A separate decimal recount
verified both sets of pair outcomes. Ranges use 4,000 joint reader
and poem draws.

## Does unexpected wording help readers picture a poem?

**Do not break ties with word surprise.** The [frozen rule](SURPRISE.md)
resolved every tie but reduced agreement with reader imagery scores on
both readings. Alone it matched 332/779 strict pairs (.426 [.322, .551]).
Less predictable additions had done well on development similes; here
we scored the entire poem and the human question was different.

| Method | Credit first → repeat | Stable right / wrong | Reversals | Tied once / twice |
|---|---:|---:|---:|---:|
| Graded | .644 → .640 | 276 / 76 | 7 | 193 / 227 |
| Graded then surprise | .615 → .626 | 427 / 239 | 113 | 0 / 0 |
| Graded then length | .702 → .685 | 475 / 175 | 83 | 23 / 23 |
| Direct | .644 → .661 | 386 / 152 | 0 | 59 / 182 |
| Direct then surprise | .609 → .623 | 466 / 286 | 27 | 0 / 0 |
| Direct then length | .702 → .723 | 531 / 200 | 20 | 9 / 19 |

Graded credit changed by −.030 [−.083, .028] and −.013 [−.080, .057].
On the 227 persistent ties, surprise was right 101 times and wrong 126.
Removing those fixed decisions from the change in stable right minus
wrong per pair leaves +.017 [−.039, .077]. The same calculation for
direct gives +.010 [−.017, .037]. Neither demonstrates a repeatability
gain. The extra reversals reflect forced choices on previously tied
pairs; the original scores, endpoints and drift are unchanged.

On 86 strict equal-length pairs, graded with surprise scored .605 → .570
versus .581 → .576 without; direct scored .570 → .581 versus .523 → .552.
This sensitivity does not rescue the overall screen.

Run [surprise_predict.py](surprise_predict.py) with the private study
directory, pinned [local model](../hauser-simile-quality-v1/README.md)
directory and new private output path. Run [surprise.py](surprise.py)
with the study directory and that output for the [aggregate](surprise.json).
All 348 word predictions preceded the reader join. A separate fractional
recount matched 16 credits, stable outcomes and reversals. Ranges use
4,000 crossed poem and reader draws on the exposed panel.

## Is a second reading worth it for choosing rankings to show?

**No clear gain over selecting the largest first-pass gaps.** Keep an
order only if both readings strictly agree. For comparison, show the
same number of orders using the largest absolute score differences
from the first reading alone. Accuracy here excludes withheld pairs,
unlike the full-panel credit above. Compare within rows: the rules
select different pairs, and the number shown varies across methods.

| Method | Shown / 779 | Repeat agreement right / wrong | Accuracy | One-pass gap accuracy | Difference [95%] |
|---|---:|---:|---:|---:|---:|
| Graded | 352 | 276 / 76 | .784 | .761 | +.023 [−.069, .096] |
| Direct | 538 | 386 / 152 | .717 | .700 | +.017 [−.001, .047] |
| CWR | 77 | 65 / 12 | .844 | .834 | +.010 [.000, .023] |
| Confidence | 689 | 429 / 260 | .623 | .626 | −.003 [−.043, .021] |

CWR's high accuracy covers less than a tenth of strict reader pairs.
At the graded method's 352 orders, **one direct reading** reached .728.
The two-reading graded advantage of +.056 [−.085, .168] is uncertain.
These results and the [story comparison](../hbq-cohesentia-repeatability-20261215/README.md)
give little reason to require repeats solely for filtering rankings.
Repeated judgments remain necessary to measure reliability.

This exploratory comparison on opened data matches coverage retrospectively,
not a preset deployment threshold. Average over all ways to split equal
gaps at the boundary; fractional expected counts are not observed wins.
Recompute strict reader pairs, coverage and cutoffs in each of 4,000
joint reader and poem draws. Omit 501 draws showing no CWR orders for
that row, and one with too few direct orders for the cross-method
comparison. All other draws had support. A separate rational recount
verified the one-pass point estimates and the repeat counts matched
the original study. Run [selective.py](selective.py) with the four
[repeat arguments](REPEAT.md) for [full results](selective.json).

## Can repeated readings improve on word count?

**No clear advantage over length alone.** A longer-first baseline earned
.6393 [.499, .753] on 779 strict reader-mean pairs. We tried reversing
that order or breaking a length tie only when both readings gave the same
strict order. Otherwise we kept the word-count decision, including ties.

| Override | Reversals right / wrong | Length ties broken right / wrong | Remaining ties | Credit | Minus length [95%] | Cycles |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 119 / 63 | 32 / 26 | 28 | .7150 | +.076 [−.051, .205] | 33 |
| Graded | 60 / 25 | 26 / 14 | 46 | .6919 | +.053 [−.020, .134] | 53 |
| CWR | 34 / 3 | 5 / 4 | 77 | .6797 | +.040 [−.013, .130] | 0 |
| Confidence | 115 / 124 | 39 / 32 | 15 | .6322 | −.007 [−.163, .154] | 27 |

A cycle means A beats B, B beats C and C beats A. We counted strict
cycles among all 9,880 triples of the 40 rated poems, without selecting
on reader preference. A stable model comparison on one pair and a
length fallback on another can contradict each other. Do not use this
pairwise rule to sort poems.

After seeing the cycles we tried sorting by mean score across readings,
then by length only for exact ties. This guarantees a consistent ranking.

| Mean then longer | Credit | Remaining ties | Minus mean alone [95%] | Minus length alone [95%] |
|---|---:|---:|---:|---:|
| Direct | .7105 | 19 | +.056 [.014, .094] | +.071 [−.065, .208] |
| Graded | .6964 | 23 | +.040 [−.012, .093] | +.057 [−.055, .172] |
| CWR | .6752 | 74 | +.155 [.031, .252] | +.036 [−.019, .125] |
| Confidence | .6142 | 1 | +.001 [−.001, .008] | −.025 [−.185, .146] |

Length helped resolve direct and CWR ties here. That does not justify
rewarding verbosity: the reverse comparison, adding judgments to length,
remains uncertain. Neither rule measures how well an image serves a poem.
Both consume both passes, leaving no independent repeat of either rule.
Credit gives half for ties. These exploratory ranges use the same 4,000
paired reader and poem draws as the repeat analysis. Run
[override.py](override.py) with the four [repeat arguments](REPEAT.md)
for [aggregate results](override.json).

## How much of the gain comes from replaying a fixed rule?

For each tie-break, subtract the original method's net repeated correct
orders (right twice minus wrong twice). If both readings tied, applying
the same lookup twice cannot measure a change in judge reliability.

| Base → tie-break | Extra net orders | From double ties | Remaining / 779 [95%] |
|---|---:|---:|---:|
| Graded → length | 100 | 62 | +.049 [−.017, .123] |
| Graded → sensory strength | 32 | 21 | +.014 [−.052, .089] |
| Direct → length | 97 | 87 | +.013 [−.013, .046] |
| Direct → sensory strength | 21 | 4 | +.022 [−.007, .058] |

No remaining range excludes zero. The [matched aggregate](anchor-strength.json)
uses the 40 rated poems and 4,000 paired poem and reader draws. The
direct-length analysis below draws from all 41 planned poems, including
the unrated poem, so percentile endpoints differ slightly. The point
estimates agree. A separate ordered-pair count verified all four splits.

## Does the length tie-break repeat?

**Most of the stability gain came from repeating a fixed rule.** Instead
of averaging two readings, rank each pass separately by direct vividness,
then by whitespace word count on exact ties. The 40 rated poems gained
credit on both passes, but that pattern did not carry across the two
earlier panels. All panels were already open.

| Rated poems / pass | Strict pairs | Words | Direct | Then longer | Change vs direct [95%] | Ties resolved right / wrong / left |
|---|---:|---:|---:|---:|---:|---:|
| 27 | 351 | .540 | .610 | .623 | +.013 [−.043, .065] | 50 / 41 / 13 |
| 28 | 377 | .541 | .565 | .553 | −.012 [−.073, .047] | 43 / 52 / 9 |
| 40 first | 779 | .639 | .644 | .702 | +.058 [.012, .099] | 140 / 49 / 24 |
| 40 repeat | 779 | .639 | .661 | .723 | +.062 [.015, .099] | 142 / 45 / 23 |

Every paired range against length alone crossed zero. The earlier panels
have no matched repeat grades. See also [two other sources](../hbq-poetry-tiebreak-20261216/README.md).

| 779 strict reader pairs | Right twice | Wrong twice | Flipped | Tied once | Tied twice | Net stable |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 386 | 152 | 0 | 59 | 182 | .300 |
| Then longer | 531 | 200 | 20 | 9 | 19 | .425 |

Net stable rose by .125 [.030, .201]. But 125 correct and 38 wrong
orders came from applying word count twice when **both** direct grades
tied. That explains 87 of 97 extra net correct orders. Removing that
contribution while keeping the same denominator leaves +.013
[−.013, .048]. All 20 flips arose when one pass tied and the other
favored the shorter poem. This is weak evidence for improving the
judge itself. The underlying scores, ceilings and drift do not change.

Run [length_replay.py](length_replay.py) with the private study root
followed by the four [repeat arguments](REPEAT.md) for the
[aggregate](length-replay.json). Paired percentile ranges use 4,000
poem resamples with fixed reader means for 27 and 28; the 41-poem
study resamples readers and poems jointly, dropping unobserved and
equal means in each draw. Pair credit gives half for ties. Panel
differences are descriptive; the poems differ and readers overlap.

## Design and limits

The frozen selection took all 41 remaining identity-qualified H/S poems
from on006648 after excluding prior selections, controls and three source
variants. The [earlier 27 and 28 poems](../hbq-poetry-confidence-reader-expansion-20261223/README.md)
informed the design. Prior metadata checks found no known model use of
these 41 texts but cannot rule out unrecorded or training exposure.
This is a prospective within-source test with a shared reader pool,
not independent replication.

One tools-off GPT-6.1 Sol high reading per poem per method yielded
123 locally verified receipts, with 41 numeric scores per method.
The weighted six-question bank came first, then graded imagery and
direct vividness, each in a separate session. The confidence projection
reuses the bank. The later repeat kept order fixed; order effects and
inter-judge reliability are unavailable. Local receipt checks do not authenticate
the backend. Predictions were frozen before projecting the selected
existing behavioral ratings (ds006648 1.0.0).

Of 2,091 reader–poem slots, 1,973 joined and 118 did not. One poem
had no joined ratings, leaving 47–51 ratings per included poem. Nothing
was imputed or replaced. One of 780 pairs tied on reader means and was
excluded. Correct orders earn 1, model ties ½, reversals 0. Ranges are
paired percentile summaries from 4,000 joint poem and reader bootstrap
draws (seed 20261217), not intervals treating pairs as independent.
The preset screen required ≥20 poems, ≥100 strict pairs, ≥.05 gain over
CWR, no deficit to either direct or words and fewer ties than CWR. It did
not require statistical superiority. The four cuts were frozen secondary
checks and cannot change the screen.

[Primary counts](primary.json) · [Secondary matrices](resolution.json).
Run `python -B recount.py` in this directory to verify credits, the screen
and all four cutoff results from public counts. A separate private
calculation from individual ratings verified all primary order partitions
and mapped errors. The public counts cannot reproduce reader joins,
bootstrap draws or native execution. Text, responses and ratings stay private.
