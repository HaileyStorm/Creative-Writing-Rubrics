# Can automatic metrics select the stronger simile for the same sentence?

**HAUSER Quality scored .542 and BERTScore large .538** on the
[development split](PROTOCOL.md). The paired difference was +.004
[−.179, +.197]. Of 74 pairs with different mean human scores, the
two methods agreed with the raters together 28 times and both missed
18 times. Of the remaining 28, Quality got 15 right and BERTScore 13.
This offers little basis for preferring one over the other.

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
