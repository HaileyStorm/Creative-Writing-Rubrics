# OpenMEVA: sensitivity to two missing CWR scores

On the same 46 strict-reference pairs, CWR's equal-opening credit stays
above the saved direct comparator for every coherent completion of the
two missing scores from 0 to 100. The attainable CWR-minus-direct range
is **+6.0 to +16.4 percentage points**. This does not impute, admit, or
repair either CWR score.

The 25 retained completed story records cover five openings. The saved
reference projection has valid scores for all 25 and the direct arm has
all 25 values. The two unavailable CWR scalars belong to separate
openings and each excludes four strict pairs. Of 50 planned pairs, four
reference means tie, 38 strict pairs have both predictions, and the
eight remaining strict pairs are the sensitivity scope.

| Match and weighting | CWR credit | Direct credit | CWR minus direct |
| --- | ---: | ---: | ---: |
| Observed 38 strict pairs; equal opening | .8556 | .7078 | +.1478 |
| All 46 strict pairs; equal opening | .7644 to .8689 | .7044 | +.0600 to +.1644 |
| All 46 strict pairs; pooled | .7609 to .8696 | .7065 | +.0543 to +.1630 |

All methods use one common denominator per row. On each strict pair a
matching direction earns 1, a reversal 0, and a prediction tie 1/2.
The exact averaging in the second row weights the five openings equally,
using each opening's full strict pair count (four with nine pairs and one
with ten). For each missing story, vary its single score through 0 and
100, all observed score thresholds in its opening, and one
representative inside each interval. These choices exhaust all strict
comparison and equality patterns for that score. The two missing cases
share no within-opening pair, so the per-opening extrema can occur
together. No statistical independence is assumed. A separate direct
threshold sweep reproduced both weighting regimes' exact results.

If all eight excluded pair credits were allowed to vary independently
from 0 to 1, the equal-opening lower bound would be −0.0044. That
scenario assigns incompatible orderings to the same missing story.
It is a looser mathematical outer bound, not an attainable completion.

This is a finite counterfactual on saved, selected development evidence.
The unknown scores could fail gating or remain unavailable; they are not
estimates of plausible grades. The result is not a confidence interval,
population superiority, independent human validation, or candidate
promotion. Pairs share stories; reader overlap, original display and
model exposure remain unknown. The direct and CWR methods differ in
scoring construct and resolution. No raw benchmark source, new human
rating, held request, running job, or provider was accessed.

An aggregate-only publication can report the totals, matched credits and
rounded bounds above without including opening/story identifiers,
individual values, threshold scores or extremizing assignments. The
private aggregate and these scripts emit none of those item-level values.

## Reproduce privately

```powershell
python -B analyze.py --freeze <retained-prediction-freeze.json> --reference-projection <already-opened-selected-scores.json> --output <new-aggregate.json>
python -B recount.py <retained-prediction-freeze.json> <already-opened-selected-scores.json> <aggregate.json>
```

The analyzer verifies the exact two retained input SHA-256 commitments and
their plan/selection/source bindings. It writes aggregate JSON only and
refuses to overwrite an existing output. The independent recount uses
the same committed inputs and a different rank-threshold calculation.

This supplements the [original matched development report](../openmeva-roc-matched-development-v1/REPORT.md).
