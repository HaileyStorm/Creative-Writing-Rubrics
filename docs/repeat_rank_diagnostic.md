# Per-item leave-one-repeat-out rank diagnostic

`hbqrs.repeat_rank_v1.per_item_leave_one_repeat_out` is an opt-in pure function
for a complete item-by-repeat matrix. It loads no files, reads no reference
labels, sends no model requests, and changes no canonical score or old report.

```python
from hbqrs.repeat_rank_v1 import per_item_leave_one_repeat_out

# Entirely invented scores: rows are items, columns are repeats.
result = per_item_leave_one_repeat_out([[1, 1, 1], [2, 2, 2], [3, 3, 3]])
assert [row["rho"] for row in result["correlations"]] == [1.0, 1.0, 1.0]
```

For each omitted repeat r, the function computes one remaining-repeat mean for
each item i, then correlates the two vectors across the same items:

```
held_out[i] = scores[i][r]
other[i] = (sum(scores[i]) - scores[i][r]) / (repetitions - 1)
rho[r] = Spearman(held_out, other)
```

Require at least two items and two repeats, equal row lengths, and finite
`int`, `float`, `Decimal` or `Fraction` scalars. Booleans, missing scores,
numeric strings, nonfinite values and malformed matrices raise `ValueError`;
the helper never silently drops or imputes values. Inputs are not mutated.

Means and average tied ranks use exact fractions, with no epsilon or rounding.
Finite floats retain their exact binary values; use `Decimal` when decimal
token semantics are required. Spearman's final square root is a floating
approximation. Each record also retains its exact correlation sign and exact
squared correlation as numerator/denominator. A constant held-out vector,
constant other-repeat means, or both produce null with an explicit reason.
Each result records the item and repeat dimensions under the new policy
`per_item_leave_one_repeat_out_tied_spearman_v1`.

## Historical bug and compatibility

The historical source
`evaluation-results/hbq-multisample-repeatability-v1/analyze_study.py`, SHA256
`65b049c3afd02aef0bd758093510f4ce6294dd14187f534a03943365c7d7751b`,
contains a transposed-axis expression in `_quality`. It averages the columns
of the item-by-other-repeat matrix rather than averaging within each item.
The affected field is
`quality_sensitivity.per_repeat_rank_reliability_vs_other_repeats`.

For five repeats, the old expression produces four across-item values. If the
item count differs from four, the historical correlation helper returns null
for unequal lengths. At four items, the lengths happen to match and a numerical
but misaligned result can be produced. The invented tests cover both shapes.
This is distinct from a legitimate constant-vector null.

The historical analyzer and its saved results remain unchanged. This new
helper is not automatically substituted into that analyzer or any old
receipt. Any corrected analysis needs a separately named, source-bound output
and explicit input provenance; it must preserve the old field as historical
evidence. No historical result is recalculated or published by this module.

These correlations describe finite repeats of the same items. The omitted
repeat is separate from its own other-repeat mean, but diagnostics overlap
across omissions and may share prompts/items. They are not human alignment,
independent replications, calibrated quality, or population reliability.
Across different cohorts or rubric versions, differences may be confounded by
item selection and method changes. No such inference follows from this helper.
