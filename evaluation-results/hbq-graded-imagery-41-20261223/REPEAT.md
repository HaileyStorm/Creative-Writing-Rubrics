# Prospective second reading of the graded imagery panel

Frozen after the [first panel](README.md), before any second reading.
Question: does graded imagery produce more repeatable reader-aligned
distinctions than direct vividness? The two methods nearly tied on the
first pass. This is conditional on that known result, not confirmation
on new poems, new readers or a new judge.

## Collection

Repeat the full 41-poem schedule, including the poem with no reader
match, once. Keep case and arm order (CWR, graded, direct), model
(GPT-6.1 Sol high), current account, tools off, prompt, context, schema,
instruction binding, executable and catalog unchanged. Keep the original
unsupported sampler controls unspecified. Use separate sessions and a
new cycle identifier outside the model payload. The 123 original
admissions remain occupied; only completed, verified first-pass slots
are repeatable. No replacement, recovery launch or retry. Verify the
full first-pass and repeat session sets are disjoint, bind allocations
and predictions to their own original execution records, and compare
prompt hashes throughout. Stop on ambiguity or validation failure;
report partial coverage and withhold the paired analysis if incomplete.

The original plan digest is
`2c7d4cc3a88a60fbc6af2f1d2d1be43b1cb12f70072b0fde81fa49ea6bf49820`.
The [analysis](repeat_metrics.py) binds first predictions and reader
projection by hash. Neither grades nor references are part of second
reading prompts. No post-result exclusions or extension.

## Decisions

Use all 820 poem pairs for the five-way order partition, and all 41
poems for score drift and endpoints. For reader alignment use exactly
the same 779 strict reader-mean pairs as before. Primary contrast:
graded minus direct in (correct on both readings − wrong on both)
divided by 779. Changes in direction or tie status and repeated ties
contribute zero. Always report both counts: this measure combines
discrimination, alignment and stability. It is not a pure repeatability
coefficient. A constant predictor earns zero. Secondary contrasts
use CWR and its shared-response confidence projection. Word count is
a fixed alignment control, not a repeated judgment.

Report both pass credits (correct plus half ties), 0–4, 1–7, 0–100
and 0–1 score distributions by endpoints, near endpoints within 10%
of the scale range, ties, average and maximum absolute drift, normalized
mean drift, and six-leaf state transitions. Resample 41 poem indices
and 51 reader indices jointly with replacement in 4,000 paired draws
(seed 20261224), keeping both passes and all methods together. Recompute
reader means and exclude unobserved and tied reference pairs in each
draw. Use descriptive 2.5th and 97.5th percentiles. These draws cannot
estimate variation across judge models or future grading runs.

Only prioritize independent replication over direct if the primary
difference is positive with its range above zero and graded credit on
the repeat is no worse than direct. Otherwise report the result without
selection. Neither outcome changes canonical scoring. No separate order
effect can be estimated with this fixed sequence.

Run `python -B repeat_metrics.py FIRST REPEAT READERS REPEAT_SHA256`
on locally verified complete projections only. This analysis does not
authenticate native execution. Data, identity mappings and receipts
remain private.
