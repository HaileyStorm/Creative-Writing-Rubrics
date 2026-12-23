# Poetry vividness: matched development pilot

A direct vivid-imagery rating agreed with readers' rankings more often than the
four-level anchored alternative: **0.6727 versus 0.6364** on the same 11 poems.
The anchored method fell short of the pre-set development screen. The existing
CWR image domain gave every poem the same score and tied all 55 pairs. Both new
methods captured more of the ordering in readers' vividness ratings on this panel.

The pilot used the 11 previously examined poems with completed historical CWR
and direct appeal judgments. A twelfth poem with a held historical request was
excluded before the pilot. Both new methods saw the same poem text and context.
Each poem was scored in two separate GPT-6.1 Sol high-effort calls, with the arm
order alternating across poems. The anchored method used four levels (absent,
faint, distinct, strong), requiring a literal quote and a description of the
evoked sensation above the absent level. The direct method used the source
instrument's 1–7 vivid-imagery scale. Saved receipts were replayed and model
ratings were frozen before the previously used reader means were reopened.

All 11 poems were scored by both methods. Readers' mean imagery ratings differed
on all 55 pairs, so every pair was available to every method. A matching order
earned 1, a model tie ½, and a reversed order 0.

| Method | Mean credit | Matches | Ties | Reversals |
| --- | ---: | ---: | ---: | ---: |
| Direct vivid imagery (1–7) | 0.6727 | 29 | 16 | 10 |
| Anchored sensory vividness (0–3) | 0.6364 | 24 | 22 | 9 |
| Historical CWR image confidence projection | 0.5091 | 28 | 0 | 27 |
| Historical CWR image domain | 0.5000 | 0 | 55 | 0 |
| Historical direct aesthetic appeal | 0.4636 | 10 | 31 | 14 |
| Historical whole CWR | 0.4545 | 7 | 36 | 12 |

The anchored score was **3.64 percentage points below** direct (−2/55 mean
credit). It cleared the coverage requirement of at least nine shared poems but
missed the required gain of at least five points over direct. It assigned seven
poems to level 2 and two to its top level; direct assigned five poems to level 6
and none to level 7. Absolute differences between these rating scales are not
comparable. The historical CWR image criteria measure broader imagery
properties, while aesthetic appeal and whole CWR address broader judgments.
The confidence projection does not establish calibrated confidence.

A post-hoc poem-level sensitivity analysis omitted each poem in turn. The anchored-minus-direct credit difference ranged from **−0.0778 to 0**, with ten negative results and one tie; none met the +0.05 screen. A descriptive 10,000-draw poem bootstrap gave a 95% percentile range of **−0.1961 to +0.1200**. It resamples poems and conditions on the observed reader means; it does not capture reader or population uncertainty, and the small exposed panel limits interpretation. [Aggregate](sensitivity-v1.json); reproduce with `python -B sensitivity_v1.py <private-study-root>` using the retained prediction freeze, original analysis and reader projection.

This is a small development panel with prior exposure to both poems and reader
ratings. The pairs reuse poems and the ratings may share readers. The model and
human procedures differ, so the result does not establish a population advantage
or general writing quality. The two new methods also differ in scale resolution
and evidence requirements; the contrast cannot isolate the effect of anchoring.
Receipt replay checked literal quotations against the supplied text; it did not
establish that the quotation supports the described sensation or that the rating
is correct.

Run `python -B reproduce.py` beside [aggregate.json](aggregate.json) to recompute
the exact fractions and the numerical screen from the public counts. With access
to the retained source aggregate, `python -B reproduce.py --project PATH` emits
the public JSON after checking the source hash. These files contain only
aggregate counts and analysis.

Source instrument: [Chaudhuri and Bhattacharya, Methods and Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12675506/).

## Do the scores separate imagery from aesthetic appeal?

**Follow-up:** The [frozen second-source check](../hbq-chaudhuri-poetry-vividness-20261215/README.md#does-the-imagery-advantage-on-conflicting-rankings-transfer)
did not reproduce the confidence advantage on opposing pairs.

The 11 poems also have [aesthetic appeal ratings](../hbq-poetry-reader-alignment-v1/README.md).
Reader means ranked **17 of 55 pairs in opposite directions** on
imagery and appeal. On those 17 pairs, the two direct prompts both
agreed with their respective reader rankings only twice. At least one
prompt tied on ten pairs. On the remaining five, both prompts followed
appeal. On the other 38 pairs the two reader rankings agreed, so a
single ordering could satisfy both questions.

| Method | All 55: imagery / appeal credit | Imagery when means disagree (17) | Imagery when means agree (38) | Model ties / 55 |
|---|---:|---:|---:|---:|
| Direct vividness | .673 / .636 | .559 | .724 | 16 |
| Direct appeal | .464 / .609 | .265 | .553 | 31 |
| Anchored vividness | .636 / .636 | .500 | .697 | 22 |
| CWR image domain | .500 / .500 | .500 | .500 | 55 |
| CWR image confidence | .509 / .273 | .882 | .342 | 0 |
| Whole CWR | .455 / .436 | .529 | .421 | 36 |
| Word count | .491 / .509 | .471 | .500 | 12 |
| Type–token ratio | .618 / .564 | .588 | .632 | 36 |

The confidence projection followed imagery on 15/17 opposing pairs
but only 13/38 agreeing pairs. **It still lost to direct vividness
overall** by .164 (paired 95% range −.440 to +.174). Its advantage
on opposing pairs was +.324 [0, +.894]; on agreeing pairs it was
−.382 [−.643, 0]. The subsets depend on the observed outcomes; one
poem participates in six of the 17 opposing pairs. This cannot be
used to choose a scoring rule before observing the readers.

Averaging the two direct prompts' credits against their own targets
rather than each other's gained .091 [−.028, +.260]. The vividness
prompt beat the appeal prompt on imagery by .209, but also led on
appeal by .027. Equal model credit across targets need not indicate
the same ordering of individual pairs.

### Within individual readers

Both dimensions were available for 547 of 561 reader–poem slots.
Of 2,805 reader–pair slots, 2,676 had all four ratings and 1,412
were strict on both axes. In **236** the same person ranked the
poems oppositely. On these slots, confidence followed the imagery
order 175 times (.742). Giving each of the 37 contributing readers
equal weight instead gives .701, versus .579 for direct vividness
and .478 for words. These are descriptive, overlapping comparisons,
not new readers or repeat grades.

Run `python -B specificity.py PRIVATE_VISUAL_ROOT` with NumPy to
regenerate [aggregate results](specificity.json). The [analysis](specificity.py)
checks the original manifest, saved predictions and projection and
recomputes both means from the previously opened panel. Pair credit
is 1/½/0 for agreement/tie/opposition. Lexical controls use casefolded
Unicode word tokens. The direct-order matrix uses imagery correctness
as rows and appeal correctness as columns (correct, tie, wrong).
The same 5,000 draws resample poems and reader IDs independently with
replacement, keeping a reader's data together across poems and axes.
Recompute both orders and strata per draw; omit ties or missing means
on either axis. All draws contributed overall, 4,982 to the opposing
subset. Ranges are descriptive percentiles, not population guarantees.

This is a post-hoc check on 11/12 selected poems; the held case stays
excluded. No independent repeat grades are available for these matched
arms. Appeal concerns the whole poem. It does not measure what a
particular image contributed or validate the [new line-level prompt](../hbq-imagery-bridge-v1/README.md).
