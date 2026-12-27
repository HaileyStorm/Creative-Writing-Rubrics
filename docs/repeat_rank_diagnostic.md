# Rank diagnostics for repeated readings

## Did the same rankings agree with readers twice?

Use `compare_repeat_orders` for two readings of the same items. For
example, the judge below ranks A above B twice, even though readers
prefer B. It gets both comparisons with C right twice.

```python
from hbqrs.repeat_rank_v1 import compare_repeat_orders

report = compare_repeat_orders(
    first={"A": 5, "B": 4, "C": 2},
    repeat={"C": 1, "B": 4, "A": 5},
    reference={"A": 7, "B": 9, "C": 3},
    score_bounds=(1, 5),
)
assert report["ranks"]["stable_strict"] == 3
assert report["outcomes"]["wrong_twice"] == 1
assert report["net_stable"] == 1/3
```

Supply one comparable group at a time, with higher scores preferred.
Use the same nonblank string IDs in every mapping, including `None`
values for missing observations. The bounds apply to the two readings,
not the reference. Numeric inputs follow the exact rules below.

- `missing_scores` counts items missing the first reading only, the
  repeat only, or both. The remaining items contribute to endpoint
  counts (first, repeat), mean absolute drift in percentage points of
  the score range, and all unordered pairs in `ranks`.
- `outcomes` excludes pairs with a missing or tied reference. Each pass
  earns one point for a correct order, half for a tie. Net stable is
  (right twice − wrong twice) divided by **all** strict reference pairs,
  including reversals and ties. A constant scorer gets zero. With no
  strict reference pairs, both credits and net are null.

Compare methods on common items. Reusing the same scores does not
establish independent repeatability. The function cannot verify run
identity, judge settings or the reference source. Pairs share items;
the output is descriptive and does not estimate uncertainty. On the
[published comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/main/evaluation-results/competitor-interim-20261214),
16 aggregate fields per method matched the three CoheSentia and four
reader imagery rows. The latter include 820 ranking pairs, of which
40 lack a reader mean and one has tied means, leaving 779 for alignment.

## Do competitors cover the same comparisons?

Use `compare_repeat_methods` to see both the available results and the
comparison restricted to items with both readings for **every** method.

```python
from hbqrs.repeat_rank_v1 import compare_repeat_methods

first = {"full": {"A": 1, "B": 2, "C": 0}, "partial": {"A": 1, "B": 5, "C": 7}}
second = {"full": first["full"], "partial": {"A": 2, "B": 5, "C": None}}
report = compare_repeat_methods(
    first, second, {"A": 1, "B": 2, "C": 3},
    score_bounds={"full": (0, 2), "partial": (1, 7)},
)
assert report["common_items"] == 2
assert report["methods"]["full"]["available"]["first_credit"] == 1/3
assert report["methods"]["full"]["common"]["first_credit"] == 1
```

Here both methods agree with the reference twice on the one shared
pair. Restricting coverage hides two errors by the full method, so
report the available results alongside the common ones. Each nested
report uses the schema above. The common report starts with the shared
items as its planned set. Missing reference values still exclude only
alignment comparisons, never score drift or rank stability.

Pass `groups={item_id: group_id, ...}` with nonblank string IDs to
compare only within prompts or triplets. Each eligible pair counts
once; larger groups contribute more pairs. Singleton items still count
toward score distributions and drift. If no shared pair survives,
alignment is null. Omit groups only when all items are comparable.

## Could missing grades change the stable margin?

Set `missing_bounds=True` on either helper. With several methods, read
`missing_bounds` inside each method's `available` report. The common
subset already has complete scores. In the example above:

```python
bounded = compare_repeat_methods(
    first, second, {"A": 1, "B": 2, "C": 3},
    score_bounds={"full": (0, 2), "partial": (1, 7)}, missing_bounds=True,
)
limits = bounded["methods"]["partial"]["available"]["missing_bounds"]
assert limits["strict_reference_pairs"] == 3 and limits["incomplete_pairs"] == 2
assert (limits["net_stable_low"], limits["net_stable_high"]) == (1/3, 1)
```

The partial method was right twice on A versus B. It ranked C correctly
against both on the first reading, so neither missing comparison can
be wrong twice. Both could still lose their correct order on repeat.
The denominator includes every strict reference pair within groups,
using shared readers when requested. With none, both limits are null.
These are conservative limits, not confidence intervals or imputed
scores. Each pair considers the declared scale endpoints separately;
the extreme choices need not be possible together for the same item.

## Did the same readers rate both texts?

By default each reference is one number. With uneven reader coverage,
different panel means can give the opposite answer from the people
who rated both texts. Pass `shared_readers=True` to either helper:

```python
scores = {"A": 3, "B": 2, "C": 1}
ratings = {"A": {"r1": 4, "r2": 1}, "B": {"r1": 3}, "C": {"r3": 5}}
report = compare_repeat_orders(
    scores, scores, ratings, score_bounds=(1, 3), shared_readers=True,
)
assert report["shared_reader_pairs_by_count"] == {0: 2, 1: 1}
assert report["outcomes"]["right_twice"] == 1
```

The overall mean for A is 2.5, below B's 3. The only reader of both
preferred A. C has no shared readers, so both its pairs are missing
for alignment but still count for model stability. The example reuses
scores to illustrate the calculation; it is not repeat evidence.

Use consistent nonblank reader IDs and comparable rating scales.
An absent reader or a `None` score means unavailable; zero is a score.
Use `None` or an empty mapping for an unrated item. The histogram counts
pairs by number of shared ratings before excluding reference ties.
The direction compares means over those readers, not majority votes.
Different pairs can have different readers and even form a cycle.
Do not interpret the result as a single overall reader ranking.

On the [matched-reader imagery check](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/ed3f4c2009a1f17ca44dd91004fd2c5fd87b24c5/evaluation-results/hbq-control-imagery-transfer-v1#does-reader-matching-matter-on-the-previously-opened-poems),
the helper reproduced both credits and net stable for all four methods
on 771 strict pairs and on 86 strict pairs of equal word count. Of 820
pairs overall, 40 lacked overlap and nine tied on the shared ratings.

## What if the drafts were graded on different passes?

Suppose a writer saves A's first score and compares it with B's latest
score. A wins on both matched passes (2 vs 1, then 4 vs 3), but loses
that comparison (2 vs 3). To check this, use `cross_readings=True`
with either function. Use it only when scores share a scale across passes.

```python
mixed = compare_repeat_orders(
    {"A": 2, "B": 1}, {"A": 4, "B": 3}, {"A": 5, "B": 3},
    score_bounds=(1, 5), cross_readings=True,
)["cross_readings"]
assert mixed["right_twice"]["can_reverse"] == 1
```

Each pair contributes once to `all_pairs` and, if the reference is
strict, once to its original outcome row. For multiple methods, see
`cross_readings` inside each available and common report. Across the
four ways to choose one recorded score per draft:

- `separated`: the same draft always scores strictly higher.
- `can_tie`: a tie and just one strict direction are possible.
- `can_reverse`: either draft can win, even if a tie is also possible.
- `always_tied`: all four combinations tie.

These are observed possibilities, not four independent trials or a
forecast of future grades. Even separated scores can consistently favor
the draft readers like less. Omit the option for the original report.

## Did another method repair the same mistakes?

Add `baseline="full"` to the example above. Each other method now has
a table at `report["methods"]["partial"]["common"]["transitions_from_baseline"]`
(replace `partial` with its name). The example has one pair in
`table["right_twice"]["right_twice"]`.

Rows are baseline outcomes and columns are the other method's outcomes
on exactly the same pairs. Read `table["wrong_twice"]["right_twice"]`
for repeated errors consistently corrected. Check the reverse cell for
lost correct orders. A move to `tied_twice` removes an error without
showing which item is better. `became_tied` and `tie_broken` describe
changes between readings **within** a method. A reversal means the
two readings made opposite strict choices.

Each table totals the common strict reference pairs, excluding missing
and tied references and respecting groups. Row and column sums recover
the corresponding common outcome counts. An empty comparison returns
all zeros. Omit `baseline` for the original output without tables.

## How well does one reading track the others?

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
