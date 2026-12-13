# OpenMEVA: how choice of a saved rating changes the comparison

CWR's observed lead over the direct comparator can disappear into a
tie, but does not reverse under this finite stress test. With openings
weighted equally, CWR minus direct ranges from **0 to +25.33 percentage
points**. The pooled range is **0 to +26.19 points**.

The test retains every within-opening pair whose two stories have both
saved predictions: **42 of 50 planned pairs**, split 6, 6, 10, 10 and
10 across the five openings. The other eight pairs lack a CWR scalar
for one story and stay excluded. This test changes the reference
construction; it does not complete the missing CWR scores.

| Reference and fixed weighting | Eligible pairs | Equal-opening CWR minus direct | Pooled CWR minus direct |
| --- | ---: | ---: | ---: |
| Saved five-rating mean, reference ties excluded | 38 | +.1478 | +.1579 |
| Saved five-rating mean, reference ties receive half credit | 42 | +.1333 | +.1429 |
| One saved entry per story, reference ties receive half credit | 42 in every assignment | 0 to +.2533 | 0 to +.2619 |

For each opening the analysis enumerates all 3,125 choices of one of five
saved rating entries for each of its five stories. A story's selected
rating is used for every pair containing it. Reference ties give both
methods half credit; on a strict reference, a tied prediction earns half
credit for that method. The pair denominator and each opening's weight
stay fixed, including when a reference tie appears or disappears. The
two unavailable CWR cases still have saved entries but their assignments
cannot affect the analysis. Since no comparison crosses openings, each
opening can attain its own minimum or maximum concurrently; this
establishes the sharp endpoints for the defined stress test without any
assumption of statistical independence or equiprobable assignments.

Of 38 original strict mean directions, 13 remain in that direction for
every allowed choice, 25 can tie, and three can reverse. All three
potential reversals are among the 25 pairs that can also tie. Each of
the four mean-tied pairs can become strict in either direction. These
are per-pair possibilities; they need not be simultaneously realizable
by one shared story assignment.

These are previously opened rating entries, not authenticated distinct
people or identified rater panels. The test permits different saved
entries for different stories; it does not model a new annotator panel
or the probability of each scenario. Reader overlap and display are
unknown, the retained study is retrospective and exposed, and the
predictions may measure different constructs. The results are not a
confidence interval, population inference, candidate promotion, or proof
that either model measures human preference. No new reference was opened,
and no provider or retained attempt was accessed.

## Reproduce

```powershell
python -B analyze.py --freeze <retained-prediction-freeze.json> --reference-projection <opened-selected-reference.json> --output <new-aggregate.json>
python -B check_invented.py
```

The analyzer binds the two exact saved inputs and writes an aggregate
only. The separately written invented check compares the production
method with exact direct fractional arithmetic for a missing story,
strict and tied outcomes, and an all-tie case. No individual rating,
story ID, model-facing text, opening ID, or extremizing assignment is
included in the output.

See also the [matched development report](../openmeva-roc-matched-development-v1/REPORT.md).
