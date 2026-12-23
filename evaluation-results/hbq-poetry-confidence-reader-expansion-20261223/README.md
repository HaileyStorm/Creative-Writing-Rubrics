# Poetry imagery: do confidence rankings agree with individual readers?

On 28 additional poems, the confidence projection eliminated every model tie but scored only **0.011 above direct vividness** against individual readers. The paired 95% interval spans −0.061 to +0.084. This is too uncertain to prefer confidence as an ordering rule. Neither the confidence projection nor the tie-break is a change to canonical scoring.

Both on006648 panels are exposed development data. Each of 51 behavioral readers contributes equally: first average within that reader's strict poem pairs, then average across readers. A correct ordering earns 1, a model tie 0.5 and a reversed ordering 0. A reader tie or a missing rating removes the slot for every method. The peer comparator uses the average of the 43–50 *other* readers who rated both poems. It has far more observations than one model judgment and is not a human ceiling.

| Equal-reader ordering credit | 27 poems | 28 poems |
|---|---:|---:|
| Canonical six-leaf image score | .5231 | .5036 |
| Confidence projection | .6004 | .5656 |
| Direct vividness | .5610 | .5545 |
| Direct vividness, confidence breaking ties only | .5859 | .5637 |
| Whitespace word count | .5026 | .5436 |
| Other readers | .6443 | .6652 |

The projection averages the saved confidence for YES and one minus confidence for NO using the assessed leaf weights, excluding unassessable and inapplicable leaves. It uses self-reported confidence, not a calibrated probability. The tie-break preserves every strict direct ordering.

| Reader–pair slots | 27 poems | 28 poems |
|---|---:|---:|
| Possible | 17,901 | 19,278 |
| Missing at least one rating | 1,014 | 1,058 |
| Reader ties | 5,118 | 5,197 |
| Strict | 11,769 | 13,023 |
| Model ties: canonical / confidence / direct | 10,818 / 62 / 3,422 | 12,073 / 0 / 3,493 |
| Readers favoring confidence / equal / favoring direct by credit | 30 / 2 / 19 | 29 / 0 / 22 |

| Paired difference with 95% percentile interval | 27 poems | 28 poems |
|---|---:|---:|
| Confidence − canonical | +.0773 [.0156, .1402] | +.0620 [−.0036, .1315] |
| Confidence − direct | +.0394 [−.0212, .1001] | +.0111 [−.0608, .0835] |
| Tie-break − direct | +.0248 [.0010, .0480] | +.0092 [−.0186, .0385] |
| Confidence − other readers | −.0439 [−.0997, .0201] | −.0996 [−.1728, −.0170] |

The change in confidence's advantage over direct between panels is −.0283 [−.1221, .0613]. The smaller point estimate on the second panel does not establish a real difference between panels. The second panel's gap to the peer comparator does suggest that eliminating ties alone leaves substantial disagreement with readers.

The 4,000 bootstrap draws (seed 20261223) resample reader identities together across panels and poems separately within panels. Pair weights are products of sampled poem multiplicities. Each draw recomputes peer directions after removing every copy of the focal reader, requiring at least two distinct remaining peers. No draw was undefined. Earlier fixed-peer intervals need not match. The original 27-poem pooled counts for canonical, confidence, direct and peers reproduce exactly. The [aggregate](individual-v2.json) includes pooled counts, intervals and source hashes.

These comparisons condition on retained predictions. They do not capture model rerun variability, source selection, possible differences in presentation, or the fixed block design. The panels share readers. No new ratings or model calls were used. Agreement with imagery ratings does not demonstrate literary effectiveness or revision utility.

## Did the same method track the same readers on different poems?

For 31 of 49 readers with a strict winner on the first panel, the same
method won on the second. The other 18 switched. Here a win means higher
ordering credit against that reader's imagery ratings; readers never
evaluated the methods themselves.

| Higher credit on 27 poems | Confidence higher on 28 | Direct higher on 28 | Mean confidence − direct on 28 |
|---|---:|---:|---:|
| Confidence | 20 | 10 | +.0293 |
| Equal | 1 | 1 | — |
| Direct vividness | 8 | 11 | −.0103 |

Some agreement is expected simply because confidence won more often on
both panels. Randomly matching the 49 readers across panels while keeping
the margins gives an expected (30 × 28 + 19 × 21) / 49 = **25.3** matches.
The two readers with a first-panel tie are shown but excluded from this
calculation and from the contrast below. Nobody tied on the second panel.

The difference in second-panel advantages was **+.0396**. Its descriptive
95% range was [−.0153, +.0902] resampling readers alone and
[−.0733, +.1157] resampling readers and poems. The evidence does not
support choosing an imagery measure for a reader based on the first panel.
This is a retrospective comparison on disjoint poems with shared readers,
not repeated grading or a test of literary effectiveness.

[Aggregate](reader-transfer.json) · [Analyzer](reader_transfer.py).
Run `python -B reader_transfer.py STUDIES ADAPTERS` with the roots below.
Each of 4,000 draws carries the same sampled reader identities across
panels. The crossed analysis independently resamples poems within each
panel, recomputes the first-panel groups and weights each strict pair by
the product of its poem counts. Neither analysis had undefined draws.
An independent exact-fraction count reproduced the table and contrast.

## Does CWR distinguish poems when readers agree?

Often it ties them. When one group of readers preferred a poem's imagery
by at least two to one, a separate group picked the same poem about **91%**
of the time on both panels. The canonical six-question image/language
score tied 162.3 of 183.3 such comparisons on average on the first panel
and 190.4 of 201.3 on the second. Reader disagreement alone cannot explain
the lack of distinctions.

| Predictor | Strong consensus, 27 poems | Strong consensus, 28 | Remaining, 27 | Remaining, 28 |
|---|---:|---:|---:|---:|
| Canonical six-question score | .555 | .506 | .513 | .515 |
| Confidence, same six questions | .772 | .656 | .584 | .544 |
| Confidence, two imagery questions | .720 | .693 | .588 | .553 |
| Confidence, concrete detail alone | .673 | .647 | .551 | .581 |
| Direct vividness | .670 | .613 | .544 | .522 |
| Word count | .508 | .589 | .530 | .545 |
| Screening readers' majority | .911 | .912 | .654 | .627 |

On strong pairs the six-question confidence advantage over direct vividness
was +.102 [−.060, +.276] and +.042 [−.140, +.218], respectively.
Restricting confidence to the two imagery questions gave +.050
[−.100, +.199] and +.079 [−.072, +.227]. The better projection switches
between panels. Neither consistently beats direct across resamples.
Reader consensus is informative for diagnosing lost distinctions, but
it is unavailable for a new poem. No reader-based selection rule or new
scoring default follows.

**How to read this comparison.** Each of 2,000 random splits assigns
25 readers to screening and 26 others to evaluation, using the same split
on both panels. A vote compares a reader's two imagery ratings. Missing
ratings and equal ratings cast no vote. The screen selects pairs where
one direction gets at least twice as many votes as the other. The smallest
screening vote count was three; requiring at least 12 strict votes changed
each strong-pair credit by less than .005. The remaining column uses the
complement of the original two-to-one screen, including screening ties.

Unlike the equal-reader result above, each pair with a strict evaluation
majority gets equal weight within its split. A tied prediction earns half
credit. The strong screen selected 189.1/351 and 207.1/378 pairs on average;
5.9 and 5.8 had tied evaluation votes. Means average splits equally.
Brackets are descriptive 2.5–97.5 percentiles across splits with one paired
poem bootstrap per split, weighting pairs by both poems' multiplicities.
They are not confidence intervals for a new reader population. Splits reuse
the same readers and poems; no model grades were repeated. The screen tests
imagery judgments, not whether images serve a poem's purpose.

[Counts, ties and paired sensitivity](split-readers.json) ·
[Analyzer](split_readers.py). Run `python -B split_readers.py STUDIES ADAPTERS`
using the roots below. The adapter supplies the retained live root. The
[component loader](../hbq-poetry-image-components-20261223/image_components.py)
checks the two opened panels. An independent directional vote count
reproduced credits, ties and correct and wrong counts for all seven methods
in all three subsets.

### Which distinctions did aggregation lose?

Among the strong pairs above, just over half of the canonical ties had
**identical answers to all six questions**. The rest differed only on
figurative language: YES versus NOT_APPLICABLE, with five other YES
answers. Any positive weighted average of assessed binary answers must
still give both poems full credit. Counting YES answers instead favors
the poem judged to use figurative language successfully, but that choice
agreed with the separate reader majority only .138 and .369 of the time.
This does not justify rewarding non-applicability either.

| Panel and reason for tie | Mean scored pairs | Screening majority | YES count | Six confidence | Two imagery confidences | Direct | Words |
|---|---:|---:|---:|---:|---:|---:|---:|
| 27 · identical verdicts | 86.9 | .880 | .500 | .711 | .778 | .680 | .578 |
| 27 · applicability only | 75.5 | .929 | .138 | .785 | .633 | .608 | .563 |
| 28 · identical verdicts | 99.8 | .922 | .500 | .660 | .725 | .650 | .590 |
| 28 · applicability only | 90.6 | .907 | .369 | .656 | .667 | .573 | .578 |

Even when **direct vividness also tied** within identical verdicts,
the two imagery confidences scored .739 and .755 on 28.8 and 26.3
comparisons per split. Sensitivity ranges were wide [.412, 1] and
[.395, 1]; one of 2,000 poem resamples on the first panel had no such
pair and was omitted from its range. These are nested subsets, not
extra observations. The separate vote recount also matched all eight
predictors on the three tie subsets in each panel. See the
[four-panel check of the tie-break](../hbq-poetry-image-components-20261223/README.md#should-imagery-confidence-break-direct-vividness-ties)
before applying this result to other poetry.

## Reproduction

The [calibration correction](../hbq-poetry-confidence-scoring-step-20261221/README.md)
changed the source file used to load the two panels. This analysis calls
its panel loader, not its calibration calculation. Repeating the analysis
with the corrected source reproduced every estimate, count and interval
in `individual-v2.json`. Only `script_sha256` and `source_sha256` differ.
The complete rerun output has SHA-256
`13021583e71e74528b5651d7391d360bfea0752d308b9805e0d044cb298ea4f9`.

From the repository root on the original host, with Python and NumPy, point STUDIES to the retained private studies directory, LIVE to the original live acquisition root, ADAPTERS to the private graded-imagery adapter directory and SCRIPT to [individual.py](individual.py). Choose an unused output path. The script verifies historical inputs and both private adapter hashes, reconstructs reader means, and writes only aggregate results.

```powershell
python -B $SCRIPT --studies $STUDIES --live $LIVE --adapters $ADAPTERS --output $OUTPUT
```

The public aggregate alone is insufficient for regeneration. Private poems, participant records, native receipts and per-case predictions are excluded.
