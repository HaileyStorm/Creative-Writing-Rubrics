# TTCW lexical comparison within generators

## Can a generator comparison match the expert ordering without the story?

**Yes on this selected panel.** CWR and type/token ratio (TTR) each
earned 20/22 within-plot credits. So did a baseline that saw only the
two generators' identities and expert means on *other* plots. TTR gave
exactly the same 22 directions as that baseline. CWR fixed both of the
baseline's mistakes and made two different ones. Its credit difference
was zero, ranging from −.053 to +.053 when omitting one evaluation plot
at a time with predictions fixed.

For each target pair, exclude its entire plot. Find the other plots
containing both generators and compare their mean expert scores there.
Fourteen comparisons had six such plots; eight had seven. This is a
diagnostic using privileged metadata and earlier labels, not an available
text-only judge. Using all other available scores for each generator,
even on unmatched plots, reduced expert-baseline credit to 16/22.

| Method | Correct / tied / wrong | Credit | Equal plot | Other shared plots only | Shuffle mean [middle 95%] | Draws ≥ observed |
|---|---:|---:|---:|---:|---:|---:|
| CWR | 20 / 0 / 2 | .909 | .933 | .727 | .767 [.636, .909] | 465 |
| TTR | 20 / 0 / 2 | .909 | .867 | .909 | .826 [.727, .955] | 1,694 |
| TTCW14 | 15 / 1 / 6 | .705 | .717 | .909 | .626 [.477, .773] | 1,948 |
| Oregon | 8 / 9 / 5 | .568 | .517 | .545 | .583 [.477, .705] | 6,572 |
| Holistic | 2 / 20 / 0 | .545 | .533 | .682 | .528 [.477, .545] | 6,333 |
| Compact | 0 / 22 / 0 | .500 | .500 | .500 | .500 [.500, .500] | 10,000 |
| Longer text | 8 / 0 / 14 | .364 | .333 | .227 | .355 [.227, .455] | 5,854 |

“Other shared plots only” substitutes each method's own scores for the
expert scores in the generator calculation. CWR's story-level scores
earned four more credits than its own generator comparison. This is
consistent with useful story-specific distinctions even though the
overall count did not beat the matched expert baseline.

The fixed five-method intersection contains 28 of 36 stories. Six plots
have all three generators, four have two, and two have one. That leaves
22 of 36 planned pairs, with no expert ties. Credit weights each pair
equally and gives half for a prediction tie; equal plot weights the ten
contributing plots equally. The generator baselines reuse other plots
across folds. This is post-hoc development evidence, not independent
confirmation, a causal explanation or a reason to prefer one generator.

Shuffle each method's scores among stories by the **same generator**
while holding expert scores and plot membership fixed. This retains
generator differences and score ties but breaks the original assignment
to stories. The mean enumerates all possible score pairs for each pair
of generators. The ranges and counts use 10,000 common random shuffles
(seed 20261226). They are descriptive reference distributions, not
confidence intervals, tests adjusted for selection, or repeat gradings.
Matched repeated grades are unavailable across these 28 stories.

Run `python -B plot_prior.py RETENTION_CHECKOUT` for [the aggregate](plot-prior.json).
An independent calculation grouped by generator pair and subtracted
the held-out plot from each total. It reproduced all observed credits,
both generator comparisons and exact shuffle expectations. The scripts
use only previously opened inputs; no new scores, labels or texts were collected.

## How well do scores rank works within each generator?

On the previously opened TTCW development panel, the raw type/token ratio (TTR) outperformed CWR in pooled correlation with expert means. This post-hoc analysis checks the same 28/36 common works by original generator, and checks a simple length adjustment. It uses the existing tokenization and frozen source membership; it does not generate new judgments.

| Group | Works | CWR rho | TTR rho | Length rho | CWR partial rho | TTR partial rho | CWR / TTR strict-pair credit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 28 | .712 | .781 | −.595 | .540 | .709 | 275/366 / 294/366 |
| Claude | 10 | −.212 | .767 | −.362 | −.340 | .834 | 15/38 / 31/38 |
| GPT-3.5 | 10 | .228 | .474 | −.529 | .176 | .132 | 25/41 / 29/41 |
| GPT-4 | 8 | .571 | .190 | −.286 | .605 | −.020 | 19/28 / 16/28 |

Partial rho is the Pearson correlation of average-tie rank residuals after separately regressing the method ranks and expert-mean ranks on token-count rank with an intercept. It is a linear rank adjustment, not an intervention or proof that length is controlled in all ways. All 28 have all three predictors; CWR, TTR and length have no prediction ties in the reported comparisons. Reference ties excluded from pair credit are 12 pooled and 7/4/0 by group. Expert means are derived from 42 binary ballots per work, not 42 independent experts or direct pairwise votes. Floor/ceiling rates are not meaningful for token count; these analyses do not reconstruct fixed score endpoints.

The TTR association remains higher after this adjustment in the pooled and Claude samples; CWR is higher in the adjusted GPT-3.5 and GPT-4 samples. The small groups make the estimates unstable: 2,000 paired plot-cluster bootstrap draws give a pooled TTR-minus-CWR raw-rho interval [−.136, .204] and adjusted interval [−.093, .465]. Group-specific intervals and valid-draw counts are in the aggregate. The GPT-4 adjusted result is especially fragile: 428 of 2,000 draws have undefined correlations and are excluded from its conditional interval. These intervals resample observed plots and hold the saved expert means and models fixed; they are not a population guarantee or correction for post-hoc method selection.

Every generator group contains at most one work per plot, so within-generator comparisons span different plots. The sampled works share prompts and reader/reference conditions, and original generator labels are retained metadata. This does not identify causation, establish independent confirmation, or justify replacing CWR with a lexical measure. It does show that attributing the pooled lexical result solely to generator or length is unsupported by these calculations.

The source-bound `analyze.py` uses the retained private feature freeze and original generator metadata, checks their exact hashes and joins, and writes only aggregates. `aggregate.json` includes coverage, pair partitions, ties, correlations and bootstrap counts. The private means and individual stories are not published.
