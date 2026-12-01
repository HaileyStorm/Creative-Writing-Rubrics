# Grouped paired-reference diagnostics V1

`hbqrs.grouped_reference_v1.compare_grouped_reference` is a pure, opt-in analysis
function. It loads no files, calls no models, authenticates no evidence and
changes no scoring, admission, historical analyzer, receipt or default policy.
Its intended repository paths are `src/hbqrs/grouped_reference_v1.py`,
`tests/test_grouped_reference_v1.py` and this document under `docs/`.

Each input row contains exactly:

```python
{"id": "item-a", "group": "prompt-a",
 "reference": {"quality": 2},
 "scores": {"baseline": {"quality": 1}, "candidate": {"quality": 2}}}
```

Call with `dimensions=["quality"]`, `baseline="baseline"`,
`candidate="candidate"` and optional `score_bounds=(0, 5)`. Supply at least one
complete group, exactly two distinct items per group, exactly two named arms
and the same complete dimension set everywhere. The test fixture is a complete
invented worked example. No actual research inputs, identifiers, paths,
references, results or source commitments accompany this module.

The returned JSON-compatible aggregate contains:

- MAE with equal dimension weight per item, equal item weight within group and
  equal group weight; exact candidate-minus-baseline and paired group
  wins/ties/losses. Lower MAE is better; negative difference favors candidate.
- Per-dimension within-group direction counts: strict reference pairs classify
  each arm as agreement, reversal or score tie. Reference ties are counted
  separately as score tie or tie broken. Paired tables use baseline rows and
  candidate columns, with explicit denominators even if all references tie.
  Ties receive no implicit half credit and no undefined rate is invented.
- Per-arm/dimension score counts: distinct levels, largest equal-value block,
  equal unordered pairs over n(n−1)/2, and optional declared lower/upper-bound
  counts. Without bounds these last counts remain null. Bounds restrict model
  scores only and do not silently impose a reference range.

All non-Boolean finite int, Decimal and Fraction inputs retain their exact
values. A finite float is treated as its exact binary value, matching
`repeat_rank_v1`. A caller preserving JSON decimal lexemes can parse numeric
tokens as Decimal before calling. MAE and differences return exact numerator
and denominator; there is no lossy float display. No tolerance, rounding,
fitted transform, composite dimension, histogram bin or scale inference is
applied. All supplied dimensions must be commensurate for equal-weight MAE;
the caller must establish this and consistent score/reference orientation.

Missing, nonfinite, Boolean, duplicate or incomplete input is rejected. Nothing
is imputed, replaced or silently dropped. Coverage flags are not an input to
this mathematical API; the caller must not delete a numeric score merely
because a separate coverage flag is false. A study requiring other missingness
rules needs an explicit separate protocol rather than silently using this one.

The caller owns input authorization, label separation, source/hash bindings,
group eligibility, frozen selection, native/model admission and missingness.
Item and group IDs are join keys, not evidence of independence or newness. No
individual IDs or scalar values are returned, but aggregates can still reveal
small samples: publication/disclosure review remains necessary. The outputs
are descriptive; dimensions, items within a group and shared raters are not
independent votes. There is no confidence interval, population, causal,
promotion, unused-confirmation or human-validity claim.

This code makes the declared mathematics reproducible for supplied inputs;
it does not reproduce any private study from code alone. A reproducible study
artifact must separately preserve its authorized inputs, input and method
commitments, admission evidence, grouping/scales and analysis timing. Such an
artifact may remain private. Invented acceptance proves behavior on invented
values, not accuracy of historical data or qualification of a runtime.

Related modules retain their own contracts: `pairwise_bounds` analyzes a
single scoring arm with missing-score outer bounds and half-credit ties;
`repeat_rank_v1` analyzes repeat-axis rank reliability; `paired_payload_v2`
constructs model-facing AB/BA tasks. This function does not redefine those
estimands or upgrade their persisted outputs.
