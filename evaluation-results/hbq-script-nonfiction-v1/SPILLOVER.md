# Did the extra instruction change other answers?

The audit asks the judge to check question 1 differently. A difference
on another question could reflect that instruction or ordinary variation
between readings. The [primary analysis](PROTOCOL.md) counts changed
answers on corresponding passes. This supplement asks whether disagreement
between instructions exceeds disagreement between repeats of the same
instruction. It was added during collection, before inspecting responses,
and cannot advance a candidate.

For each text and question, keep all four states distinct, including
inapplicability and insufficient evidence. Compare the two registry
answers with the two audit answers in all four combinations. Subtract
the average of the two within-instruction mismatch indicators from the
fraction of cross-instruction mismatches. For example:

| Registry | Audit | Across | Within | Excess |
|---|---|---:|---:|---:|
| YES, YES | NO, NO | 1 | 0 | +1 |
| YES, YES | YES, NO | ½ | ½ | 0 |
| YES, NO | NO, YES | ½ | 1 | −½ |

A **stable switch** is the first pattern: each instruction repeats one
answer exactly and the two answers differ. Show the direction, including
changes in whether the question could be scored. Negative excess is
possible; two passes need not represent the full range of answers.

Run `python -B spillover.py PROJECTION_JSON` after receipt verification.
For each form, report the target (16 cells), the other questions together
(176 cells), and each other question separately. Each within count has
one trial per cell; the across count has four per cell. Average excess
over both versions and included questions in each family, then over eight
families. Show the range after omitting one family. These overlapping
comparisons are not independent trials. A stable switch is neither proof
of causation nor necessarily a mistake: a contradiction in a source can
also affect coherence. No human preference is measured here.
