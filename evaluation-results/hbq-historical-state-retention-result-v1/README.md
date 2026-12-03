# Historical repeat agreement: state composition and retention

The observed four-state repeat agreement in two historical CWR panels rose
from 88.054004% to 90.525140%. An exact symmetric decomposition separates the
2.471136 percentage-point difference into +1.824213 points associated with
state composition and +0.646923 points associated with within-state repeat
retention. These are arithmetic components of a finite historical comparison.
They do not identify a causal effect of changing the rubric.

This result adds the observed decomposition to the previously published
[code-only method](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/29396e6ed10763aca72f1c2bae41840d1f16e590/evaluation-results/hbq-historical-state-retention-decomposition-v1).
It uses only four exact files from the already-public
[parent aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/d5cb9203ed59718125827fd27adc426e14cac9c7/evaluation-results/hbq-historical-leaf-repeatability-v1).
No model calls, creative text, human references or individual verdict records
were needed for this calculation. The parent source is hashed, never executed.

| Quantity | Exact fraction | Percentage or percentage points |
| --- | --- | ---: |
| Original-panel agreement | 9457/10740 | 88.054004% |
| Later-panel agreement | 4051/4475 | 90.525140% |
| Later minus original | 1327/53700 | +2.471136 points |
| State-composition component | 7492849310391135901/410744149829818473000 | +1.824213 points |
| Within-state retention component | 2657196999183707929/410744149829818473000 | +0.646923 points |

Composition and retention sum exactly to the observed difference. Signed
state-specific contributions, including cancellations, remain in
`run-01/report.json`; totals should not be read as uniform gains in every state.
All displayed decimals are rounded for reading, not used in arithmetic.

## What is being compared

The original panel contains six items and the later panel five items, with
five registered repeats and 179 historical question positions per item.
Together these give 55 runs, 1,969 item/question subjects, 9,845 state labels
and 19,690 derived unordered repeat pairs. These are different denominators.
Each subject's ten pairs reuse the same five outputs; subjects share questions,
items and prompts. None of these pair or label totals is an independent sample
size. Anonymous per-item aggregate summaries are context, not additional data.

For state s in the public pair table C, define its endpoint count e_s as its
row sum plus column sum, counting the diagonal twice. With P pairs,
p_s = e_s/(2P) and r_s = 2 C_ss/e_s. Then observed agreement is sum_s p_s r_s.
For later l minus original o, the exact decomposition is:

    composition = sum_s (p_l - p_o) (r_l + r_o) / 2
    retention   = sum_s (r_l - r_o) (p_l + p_o) / 2

The frozen method refuses to invent a retention value when a state is absent
from either panel. All four states are present in this observed comparison.
The retained states are YES, NO, NOT_APPLICABLE and CANNOT_ASSESS.

## Reproduce and check

Keep the four parent files named `result.json`, `profile.json`, `execution.json`
and `source.py` in a separate directory. Their exact byte lengths and SHA256
pins are in `protocol.json`, `METHOD.md` and `PUBLICATION_MANIFEST.json`.
No nested historical/private locator is followed. This package uses Python's
standard library only.

Run these commands from this package, replacing the absolute path placeholders:

```text
python -B analyze.py --public-package <ABSOLUTE_PARENT_DIRECTORY> --output <ABSOLUTE_THIS_DIRECTORY>/reproduced-run-01
python -B verify_aggregate.py --public-package <ABSOLUTE_PARENT_DIRECTORY> --run <ABSOLUTE_THIS_DIRECTORY>/reproduced-run-01
```

The output must be a fresh direct child of the directory containing `analyze.py`.
Existing output is refused and preserved. The independent checker reconstructs
the exact decomposition directly from the public four-by-four tables; it does
not import either analyzer or historical producer. `python -B test_invented.py`
checks invented arithmetic cases without research inputs.

The included completed rerun's report SHA256 is
`86a8d185810be62d59f17addece0ab0ebdb6e3514ec9d6d2d857a9c7097b45b6`.
Its terminal binds the report, protocol and exact published analyzer snapshot.
The frozen protocol's historical pre-run timing sentence is retained unchanged;
completion is established by the included terminal, not that sentence.
`METHOD.md` is likewise retained historical method text from the code-only
publication. Its statement that the method package contains no observed result
describes that earlier package; this result package includes the completed
aggregate and terminal in `run-01`.

## Limits

This is retrospective development evidence. Item composition, prompt groups
and rubric versions change together, so this cannot isolate a version effect.
Endpoint retention is symmetric agreement, not a temporal transition,
correctness probability or confidence calibration. Different leaves also give
the four state names heterogeneous meanings.

The calculation inherits the public parent's admission claims and does not
replay native admission or authenticate a historical provider. It establishes
no current-model repeatability, score-effective stability, comparator advantage,
literary quality, human alignment, independent confirmation or candidate
promotion. No interval, significance test or release threshold is supplied.
The package contains public-derived aggregate counts and reproducible code;
it grants no permission to redistribute private underlying records.
