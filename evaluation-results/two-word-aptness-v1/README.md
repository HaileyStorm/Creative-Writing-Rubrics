# Can a sentence reveal which metaphor fits?

**Keep the 157 reserved expressions closed.** On 143 development
expressions, the improvement in word prediction from seeing the sentence
earned .573 credit against contextual aptness. It missed the
[frozen](PROTOCOL.md) .600 threshold and trailed predictability in the
sentence alone (.606). The advantage over isolated wording was only
+.016 [−.076, .106].

[Pissani & de Almeida](https://doi.org/10.3758/s13428-025-02902-0)
asked how well a metaphor captures relevant features of its topic.
Their [released norms](https://osf.io/xk3j9/) separate that question
from familiarity and concreteness. More concrete did little better
than chance at predicting more apt. More familiar did much better.
Neither human measure is an automated baseline. These are expressions
in different sentences, not competing revisions of the same poem.

## Contextual aptness

| Higher predictor | Right / tied / wrong | Credit [95% range] | Context lift minus predictor [95%] |
|---|---:|---:|---:|
| Context lift | 5,733 / 0 / 4,271 | .573 [.514, .625] | — |
| Sentence predictability | 6,065 / 0 / 3,939 | .606 [.546, .659] | −.033 [−.082, .015] |
| Isolated predictability | 5,577 / 0 / 4,427 | .557 [.502, .610] | +.016 [−.076, .106] |
| Sentence length | 4,917 / 1,112 / 3,975 | .547 [.496, .598] | +.026 [−.053, .096] |
| Human concreteness | 5,142 / 126 / 4,736 | .520 [.466, .574] | +.053 [−.039, .135] |
| Human familiarity in context | 7,670 / 96 / 2,238 | .771 [.737, .807] | −.198 [−.270, −.134] |
| Constant | 0 / 10,004 / 0 | .500 [.500, .500] | +.073 [.014, .125] |

All methods covered 143/143. Of 10,153 pairs, 149 tied on aptness;
ties in prediction receive half credit on the remaining pairs.
The three model scores each had 143 distinct values. Log probabilities
and their differences have no common rating endpoints. No independent
repeat grades, CWR verdicts or between-judge comparisons are available.
Masking each word separately supplies two parts of a score, not repeats.

Among 219 strict pairs within connected word groups (one human tie),
lift earned .594 [.407, .694] versus sentence .662 and isolated .607.
For the change in aptness from isolation to context, lift earned .549
[.497, .595] on 10,081 strict pairs (72 ties), compared with sentence
.539, isolated .501 and concreteness .597. Change compares group means.

## Does sensory detail predict aptness?

**Neither sensory measure passed the [transfer screen](TRANSFER.md).**
Mean sensory strength looked promising for [similes competing to rewrite
the same sentence](../hauser-simile-quality-v1/README.md). Here, two-word
metaphors appear in different sentences. Neither strength nor the largest
sensory gain over surrounding words matched the sentence model. This is
a different comparison and a different human question.

| Predictor | Right / tied / wrong on aptness | Credit [95% range] |
|---|---:|---:|
| Mean across six senses | 3,813 / 0 / 4,075 | .483 [.420, .546] |
| Largest gain over context | 3,882 / 0 / 4,006 | .492 [.432, .551] |
| Strongest sense alone | 3,739 / 3 / 4,146 | .474 [.399, .548] |
| Visual alone | 3,741 / 2 / 4,145 | .474 [.391, .556] |
| Sentence predictability | 4,716 / 0 / 3,172 | .598 [.534, .652] |
| Context lift | 4,498 / 0 / 3,390 | .570 [.511, .626] |
| Sentence length | 3,946 / 873 / 3,069 | .556 [.509, .606] |
| Human familiarity | 6,091 / 79 / 1,718 | .777 [.740, .816] |

Against sentence predictability the paired gaps were −.114 [−.196, −.026]
for mean strength and −.106 [−.196, −.013] for gain. On 169 strict pairs
within connected word groups they earned .538 and .503 versus .657.
For change in aptness with context they earned .445 and .478 on 7,944
strict pairs. Visual strength ranked **concreteness** at .608 [.543, .669]
on 7,896 strict pairs. That secondary finding does not support using
visual strength to reward apt comparisons.

The [Lancaster norms](https://osf.io/48wsc/) covered both words and
some context for 127/143 expressions in 68/74 development groups. All
methods omit the same 16 incomplete phrases. Of 8,001 remaining pairs,
113 tied on aptness. Neither main sensory measure tied or reached 0 or
5. Ranges resample the original 74 groups together 4,000 times. These
fixed lookups supply no repeat judgments. The 157 reserved expressions
remain outside analysis.

Run `python -B transfer.py NORMS_CSV PREDICTIONS_JSON LANCASTER_CSV`
using the original development inputs. A separate decimal calculation
matched the strength, gain and visual counts for all three outcomes.
[Code](transfer.py) · [All matched comparisons](transfer.json)

## When familiarity points the wrong way

After seeing the primary result we separated pairs by whether the more
familiar expression was judged more apt. Omit 96 familiarity ties.

| More apt expression | Pairs | Isolated | Sentence | Lift | Lift minus sentence [95%] |
|---|---:|---:|---:|---:|---:|
| Less familiar | 2,238 | .424 | .506 | .614 | +.108 [.023, .183] |
| More familiar | 7,670 | .598 | .636 | .560 | −.076 [−.130, −.017] |

Subtracting isolated predictability helped on the smaller subset but
hurt on the larger one. Selecting which rule to use would require
knowing the reader answer in advance. A future study could deliberately
test uncommon but fitting comparisons. This split does not justify
rewarding unfamiliar wording or treating contextual predictability
as a measure of literary quality.

## Does the advantage survive a change of readers?

**It shrank from 10.8 to 2.6 percentage points and sometimes reversed.**
In each of 4,000 splits, 12 readers selected pairs where they found
the less familiar expression more apt. The other 13 judged those pairs.
On average they agreed on 1,237, reversed 1,042 and tied 104. When
readers disagreed, we scored against the second panel, even if the
more familiar expression now won.

| Pair selection by 12 readers | Mean pairs | Lift | Sentence | Isolated | Replay 12 readers | Lift minus sentence [central 95% of splits] |
|---|---:|---:|---:|---:|---:|---:|
| Less familiar fits better | 2,383 | .548 | .522 | .486 | .550 | +.026 [−.025, .067] |
| More familiar fits better | 7,374 | .575 | .628 | .576 | .861 | −.053 [−.067, −.033] |
| All pairs | 10,153 | .568 | .600 | .553 | .775 | −.033 [−.050, −.014] |

The first two rows exclude ties in familiarity or selection. Counts
precede removal of test-panel ties. Credits average split rates, with
half credit for prediction ties. Replay uses the 12 readers' mean
ordering as a predictor. On the less-familiar subset, length scored
.529, human concreteness .557 and human familiarity .450. All splits
had support. The earlier result describes a subset selected using the
answers. It overstates the advantage we observed with separate readers.
Panel size also changed. Do not advance this rule.

The [split design](SPLIT.md) followed inspection of the full-panel
results. These overlapping splits reuse 25 readers and 143 items,
holding familiarity fixed. Their ranges describe sensitivity to the
split, not population confidence intervals or independent model repeats.
All 3,575 contextual ratings reproduced the 143 published means. A
separate recount ordered pairs by familiarity and verified all four
mean transition counts, both primary credits and the paired range for
the less-familiar subset across all splits. Run [reader_split.py](reader_split.py)
with the same arguments as analyze.py plus [df_apt.csv](https://osf.io/download/hwk8g/)
for [all results](reader-split.json).

## Reproduction

Run the following from this directory with the [pinned inputs](PROTOCOL.md):

```text
python -B partition.py Norms.csv
python -B predict.py Norms.csv MODEL_DIR NEW_PRIVATE_JSON
python -B analyze.py Norms.csv NEW_PRIVATE_JSON
```

[Predictions](PREDICTIONS.md) were committed by digest before analysis.
The analysis requires those exact bytes. Other runtime builds may differ.
[Aggregate](development.json) intervals use 4,000 paired resamples of
74 word groups, conditional on the published means. All draws had
support. Pairs overlap and are not independent observations. An
independent enumeration using exact fractional references reproduced
every right, tied and wrong count. No individual scores or texts are
redistributed.
