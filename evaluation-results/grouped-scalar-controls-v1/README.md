# Grouped numeric references and fixed scalar controls

Standalone provider-free candidate; no file, network or provider I/O. Existing
repository modules, historical analyses, inputs and outputs remain unchanged.

```python
from grouped_scalar_controls import compare_grouped_scalar_controls

result = compare_grouped_scalar_controls(
    [
        {'id': 'a', 'group': 'g', 'reference': {'quality': 2},
         'scores': {'baseline': {'quality': 1}, 'candidate': {'quality': 2}}},
        {'id': 'b', 'group': 'g', 'reference': {'quality': 4},
         'scores': {'baseline': {'quality': 4}, 'candidate': {'quality': 3}}},
    ],
    dimensions=['quality'], arms=['baseline', 'candidate'], fixed_scalar=3,
)
```

Supply complete unique item IDs, nonempty group IDs, explicit dimensions and
the same named arms/dimensions on every item. Groups may have any positive
size, including singletons; at least one item, group, dimension and arm is
required. Missing, duplicate, Boolean, string or nonfinite numbers fail rather
than drop or repair rows. Extra/missing item fields also fail. Inputs are not
mutated. The function cannot detect omitted externally planned items or groups;
the caller must establish the full intended membership and eligibility.

MAE is the mean of item absolute errors within a group, then the equal mean
across groups. Per-dimension MAEs remain separate; the aggregate gives all
dimensions equal weight. This is neither item-pooled MAE nor MAE of group-mean
scores. Each arm’s paired group wins/ties/losses compares its equal-dimension
group MAE to the constant’s; lower wins and exact equality ties. Negative
arm-minus-control MAE favors the arm on this descriptive error metric.

The caller supplies a fixed scalar; this function never estimates, selects or
fits it. It does not prove the caller chose it prospectively. All data must
already be on commensurate scales. No scale, affine mapping, range, ordinal
orientation or human construct is inferred. A fixed numeric control does not
represent elicited judgment, coverage, literary interpretation or validation.

Arithmetic uses Fraction throughout. int, Decimal and Fraction retain exact
values; finite float is its exact binary value, matching CWR repeat_rank_v1.
For retained JSON decimals callers may parse tokens as Decimal before calling.
All numeric results are numerator/denominator objects, with no rounding,
tolerance or lossy float display. No raw item values or item/group IDs are
returned; caller-provided arm/dimension labels and aggregate group-size counts
remain visible. Even aggregates may disclose small samples and require review.

This is pure analysis math, not evidence admission or a study protocol. Callers
own privacy/authorization, source/receipt bindings, scale compatibility, cohort
selection, missingness, fixed-control choice and analysis timing. Groups,
dimensions, repeated people and overlapping arms may be dependent. No
correlation, confidence interval, hypothesis test, causal/rank/population
superiority, human-validity, confirmation or promotion claim is supplied.
No private data, actual research outputs, paths or experiment commitments are
included. Existing two-item grouped-reference and repeat-rank policies remain
distinct and unchanged; this candidate imposes no historical migration.

From this directory, run the invented checks: `python -B -m unittest -v test_grouped_scalar_controls`.
