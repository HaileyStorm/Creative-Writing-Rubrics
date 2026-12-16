# TTCW lexical comparison within generators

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
