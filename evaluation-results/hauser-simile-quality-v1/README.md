# Can automatic metrics select the stronger simile for the same sentence?

**HAUSER Quality scored .542 and BERTScore large .538** on the
[development split](PROTOCOL.md). The paired difference was +.004
[−.179, +.197]. Of 74 pairs with different mean human scores, the
two methods agreed with the raters together 28 times and both missed
18 times. Of the remaining 28, Quality got 15 right and BERTScore 13.
This offers little basis for preferring one over the other.

## Can one word carry the comparison?

**Do not advance the [single-word rule](PIVOT.md).** Find the added
word whose predictability improved most with the actual source, requiring
the improvement to hold against both unrelated sentences. Compared with
mean fit, this corrected five pair decisions but lost six. Both rules got
22 right and 37 wrong with no ties. Giving each source equal weight
instead of each pair slightly favored the single word, with an uncertain
gain. Simply favoring less predictable words without showing the source
did better. That direction was chosen after seeing the earlier result.

| Comparison | Sources | Strict pairs | Single word | Mean fit | Mean surprise |
|---|---:|---:|---:|---:|---:|
| Both have additions | 19 | 70 | .505 | .464 | .660 |
| Both add at least two words | 13 | 34 | .667 | .590 | .731 |
| Same positive number added | 13 | 26 | .559 | .533 | .597 |

The first row covers 70/73 rewrites, excluding 26 tied human pairs.
Single-word credit was .505 [.347, .671], paired gain over mean fit
+.041 [−.070, +.175] and gap to surprise −.155 [−.288, −.018]
(10,000 source resamples). HAUSER Quality earned .599 and BERTScore
large .594 on this support. The single word trailed surprise on every
individual rating column (.572/.494/.367 versus .654/.673/.440).
These are unbounded prediction contrasts without scale endpoints or
independent repeat judgments. Surprise alone need not make an image apt.

Run `python -B pivot.py CSV PRIVATE_PREDICTIONS` on the saved
[fit inputs](FIT.md) for the [aggregate and all controls](pivot.json).
A separate decimal recount matched the 18 main, subset and column
credits for the three methods above and all four transitions.
No reserve outcomes, new grading or scoring changes.

The [HAUSER paper](https://aclanthology.org/2023.acl-long.702/)
studies generated similes. Its raters assessed quality relative to
the literal sentence. The authors describe removing difficult and
disputed cases. This within-sentence test uses their
[released metrics and ratings](https://github.com/Abbey4799/HAUSER/tree/5c197c5a0127dabdd7938028aaa1c699ba7c6a9a)
rather than rerunning their models or reproducing the paper's pooled
correlations. Quality combines KB relevance, logical consistency and
emotion consistency in [3:2:1 proportions](https://github.com/Abbey4799/HAUSER/blob/5c197c5a0127dabdd7938028aaa1c699ba7c6a9a/code/calculate_correlation.py#L11-L18).

| Predictor | Correct / tied / wrong | Equal-source credit [95% range] |
|---|---:|---:|
| HAUSER Quality | 43 / 0 / 31 | .542 [.376, .708] |
| BERTScore large | 41 / 0 / 33 | .538 [.360, .709] |
| KB relevance | 19 / 48 / 7 | .575 [.504, .653] |
| COMET relevance | 19 / 48 / 7 | .575 [.504, .653] |
| MNLI consistency | 41 / 0 / 33 | .546 [.376, .718] |
| Emotion consistency | 37 / 0 / 37 | .511 [.363, .659] |
| BLEU2 | 39 / 11 / 24 | .557 [.400, .709] |
| ROUGE2 | 26 / 36 / 12 | .588 [.462, .709] |
| METEOR | 40 / 9 / 25 | .589 [.420, .755] |
| Lower perplexity | 34 / 0 / 40 | .493 [.340, .644] |
| Word-set Jaccard | 27 / 26 / 21 | .548 [.409, .682] |
| Longer candidate | 25 / 25 / 24 | .498 [.375, .620] |
| Constant | 0 / 74 / 0 | .500 [.500, .500] |

All predictors covered all 73 candidates. Four mean quality scores
were at 1 and three at 5. Of 101 within-source pairs, 27 had equal
human means. Counts pool the other 74 pairs; credit averages within
each of 21 literal sources then equally across sources, giving half
for a predicted tie. Consequently the displayed credits need not
match fractions computed from the pooled counts. The two high-tie
relevance rows do not supply independent corroboration. A constant
makes no distinctions.

| Quality column | Sources with strict pairs | Strict / tied pairs | Quality minus BERTScore |
|---|---:|---:|---:|
| 1 | 17 | 60 / 41 | +.019 [−.185, +.237] |
| 2 | 20 | 76 / 25 | +.010 [−.165, +.184] |
| 3 | 16 | 58 / 43 | +.081 [−.112, +.272] |

Ranges resample source groups 10,000 times, keeping their ratings
and predictions fixed. They omit rater uncertainty and source filtering,
and are not adjusted for multiple comparisons. There are no matched
repeat grades. Deterministic recomputation is not repeatability.

## Does the literal sentence help predict a good comparison?

**Do not advance source fit.** On the same 73 rewrites, we masked
each newly introduced word and measured how much the original sentence
helped multilingual BERT predict it compared with two other development
sentences of similar tokenized length. The [frozen test](FIT.md) required
at least .60 credit and a .03 lead over five controls. Fit earned .467
[.312, .627], below even the constant .500 point estimate. The range
does not establish a population deficit.

| Method | Right / tied / wrong | Credit | Fit minus method [95% range] |
|---|---:|---:|---:|
| Source fit | 31 / 0 / 43 | .467 | — |
| HAUSER Quality | 43 / 0 / 31 | .542 | −.074 [−.320, .182] |
| BERTScore large | 41 / 0 / 33 | .538 | −.070 [−.306, .167] |
| Longer rewrite | 25 / 25 / 24 | .498 | −.031 [−.276, .210] |
| Word-set Jaccard | 27 / 26 / 21 | .548 | −.081 [−.215, .073] |
| Prediction without source | 28 / 0 / 46 | .355 | +.112 [−.139, .356] |
| Count of new words | 21 / 26 / 27 | .452 | +.016 [−.239, .268] |

Using one comparison sentence at a time gave .458 and .520, reversing
15 of 74 strict orders. This is context sensitivity, not repeat grading.
Three rewrites had no eligible word and received zero on fit and the
source-free score. Excluding their pairs left 70 strict comparisons
from 19 contributing sources: fit .464 versus HAUSER .599. Against
the three individual quality columns fit earned .486, .433 and .372.
The scores are unbounded differences of log probabilities; no fixed
floor or ceiling applies. New words need not carry the image, and
predictability need not capture aptness or originality.

Run `python -B fit_predict.py CSV MODEL_DIRECTORY NEW_PRIVATE_JSON`
with the [local model files](../dutch-style-localization-v1/predict.py)
from Xenova/bert-base-multilingual-cased revision
`17016e764a76e30ed904bc251df4510f27b7f23f`. The [predictor](fit_predict.py)
uses 150 word occurrences × four contexts. Run
`python -B fit.py CSV NEW_PRIVATE_JSON` for the [aggregate](fit.json).
The [analysis](fit.py) requires the exact saved prediction hash; other
runtime builds may vary. A separate ordered-pair recount verified all
five fit estimates and reproduced the four published controls across
all rating columns. No reserve ratings entered scoring.

## Do good comparisons evoke the same senses as the source?

**The proposed sensory match failed.** The [frozen test](SENSORY.md)
compared six sensory ratings for the new words in a rewrite with the
literal sentence's profile. Subtracting average similarity to the other
20 sentences gave .412 [.237, .596] against mean human quality. Simply
averaging the new words' sensory strength gave .650 [.478, .807].
The proposed match trailed this control by .238 [.037, .442].

| Predictor | Right / tied / wrong | Equal-source credit | Match minus predictor [95%] |
|---|---:|---:|---:|
| Source-specific sensory match | 23 / 2 / 37 | .412 | — |
| Raw cosine similarity | 23 / 2 / 37 | .361 | +.051 [−.156, .269] |
| Mean sensory strength | 41 / 2 / 19 | .650 | −.238 [−.442, −.037] |
| Strongest visual word | 28 / 8 / 26 | .539 | −.127 [−.327, .071] |
| Number of matched new types | 13 / 26 / 23 | .423 | −.010 [−.204, .179] |
| Longer rewrite | 21 / 21 / 20 | .502 | −.090 [−.311, .140] |
| Word-set Jaccard | 24 / 21 / 17 | .563 | −.150 [−.404, .101] |
| HAUSER Quality | 36 / 0 / 26 | .602 | −.190 [−.465, .080] |
| KB relevance | 16 / 40 / 6 | .597 | −.184 [−.379, .005] |
| BERTScore large | 35 / 0 / 27 | .561 | −.149 [−.384, .083] |

Seven rewrites lacked a matched new word. All rows use the same 66
eligible rewrites, 85 pairs, 23 human ties and 62 strict pairs from
19 sources. This changes the baseline estimates from the full panel.
The two similarity measures have identical pooled counts but differ
on which sources they get right. Substituting each unrelated literal
for the correct one produced 605 reversals, 595 unchanged strict
orders and 40 ties. These are 1,240 dependent perturbations, not
repeated grades.

**Exploratory lead only:** sensory strength beat HAUSER Quality by
.048 [−.158, .259] on the mean and by .006, .018 and .029 on the
three individual columns. This contrast was chosen after seeing the
controls. The result does not establish that stronger sensory words
improve a simile, let alone a poem. Keep the reserve closed.

Run [sensory.py](sensory.py) with the original CSV followed by the
[Lancaster norms CSV](../../docs/visual-anchor.md). The [aggregate](sensory.json)
includes all column results. A separate decimal calculation verified
the match, strength and HAUSER point estimates and paired strength
differences on all four targets. Ranges use the same source bootstrap
as above. No model call, training or new reader judgment.

## Scope and reproduction

The 150 candidates span 44 distinct literal sentences. Two singletons
cannot form pairs. Another 21 sources (75 candidates, 106 pairs) were
reserved before this analysis. The CSV was decoded, but only development
quality and metric values entered calculations. No claim of pristine
exposure or independent confirmation follows.

Run `python -B analyze.py PATH_TO_HUMAN_ANNOTATED_CSV` with NumPy and
the exact pinned CSV in the [protocol](PROTOCOL.md). The [aggregate](aggregate.json)
stores each estimate as point, lower and upper. A separate exact recount
matched all four primary differences. No candidate text or individual
ratings are redistributed.

This is a comparator benchmark. The [CWR feature prompt](../hbq-imagery-feature-v1/README.md)
targets line 3 in a poem, whereas this task supplies a literal sentence
and its rewrite. Neither that prompt nor a direct CWR judge was tested.
Simile quality does not establish the contribution of imagery to a poem.
