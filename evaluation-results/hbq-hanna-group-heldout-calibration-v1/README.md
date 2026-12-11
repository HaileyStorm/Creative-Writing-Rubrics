# Group-held-out calibration diagnostic for HANNA

This exploratory analysis uses 48 previously evaluated stories in 24 prompt groups, with six saved direct model scores and six existing human-reference means per story. For each group and dimension, we fit an additive offset to the median human-minus-baseline residual on the other 46 stories. We apply that offset to the held-out scores and clip them to the human 1–5 scale. We also fit a constant equal to the median training reference for each dimension. No held-out group's own references enter its fitted values.

| Saved prediction or rule | Equal-group mean absolute error, 1–5 scale |
| --- | ---: |
| Baseline direct score | 1.2720 |
| Saved child20 direct score | 0.8969 |
| Fixed baseline +1, clipped | 0.7500 |
| Fixed value 3 | 0.8241 |
| Group-held-out fitted offset | 0.6360 |
| Group-held-out training median | 0.6296 |

Each group has equal weight, as do its two stories and the six dimensions. The fitted offset has lower error than the training median in 11 groups and higher error in 13. The complete dimension breakdown is in `summary.json`. The fixed +1 rule was selected after earlier development results; it is shown for context, not as a preregistered comparator.

Within the same prompt group, 118 of 144 story-pair-by-dimension comparisons have different human-reference means. Giving half credit for a model tie, baseline and the fitted offset each receive 66/118 credits with 56 model ties; child20 receives 72/118 with 28 ties. Each training-median prediction is constant within a group and therefore receives 59/118 with 118 ties. These comparisons are derived from scalar means, not direct human pairwise votes.

This panel and the analysis question have already been exposed during development. Holding out prompt groups does not remove overlap through writers, raters, model exposure or previous choices. The results describe direct six-dimension scores, not the complete CWR rubric. They do not establish generalization, superiority, an independently validated calibration, or a candidate for promotion.

The output contains aggregate data only. `project.py` checks and copies the pinned retained aggregate and reconciles the reported accounting; the underlying individual references and model outputs are not distributed here. This projection does not independently rerun or authenticate the original model calls.
