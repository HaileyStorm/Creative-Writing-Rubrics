# Can chapter choice reverse a draft comparison?

Yes, in this [six-chapter work in progress](../gray-blood-ch1-6/README.md).
The rewrite scored **2.22 points lower** on the equal-weight chapter mean
but **7.89 higher** on the whole-work assessment. The historical 70% whole-work,
30% chapter blend favored the rewrite by **4.86**. Its sign never changed
under resampling, even when the chapter evidence pointed the other way.

We reused the two published reports (original and GPT-5.6 Pro rewrite from
an author-supplied outline). For each size, take every subset without
replacement. Match chapter numbers across drafts or choose independently
(the full Cartesian product, including matches). Each choice counts once.
A reversal changes the sign of rewrite minus original relative to the
six-chapter mean difference. Error is the mean absolute departure from
that difference, in score points. No point estimates tied.

| Chapters per draft | Matched reversals | Independent reversals | Matched error | Independent error |
|---:|---:|---:|---:|---:|
| 1 | 2/6 | 11/36 | 2.02 | 4.10 |
| 2 | 1/15 | 55/225 | 1.21 | 2.77 |
| 3 | 0/20 | 69/400 | 0.68 | 1.90 |
| 4 | 0/15 | 30/225 | 0.60 | 1.38 |
| 5 | 0/6 | 0/36 | 0.40 | 0.82 |
| 6 | 0/1 | 0/1 | 0 | 0 |

The opening two chapters were the only matched pair to reverse the result
(+0.80; opposed bounds −0.26 to +1.07). Chapters 1 and 6 gave −1.39.
With three chapters, the range was −3.83 to −0.62 matched versus −6.96
to +2.52 independently. Reversals by number of shared chapters were
0/20 (three), 25/180 (two), 39/180 (one) and 5/20 (none).

For each choice we subtract the original upper bound from the rewrite
lower bound and vice versa. Even at these extremes, 57 of the 69 reversals
persisted and all matched samples of three or more favored the original
locally. These bounds address unassessed criteria within the selected
chapters, not omitted chapters or statistical uncertainty. The fixed whole-work
component kept the blend positive even at the extremes for every size.

**Practical implication:** compare corresponding passages and show both
components. Matching numbers alone may not match content after restructuring.
These are exhaustive, overlapping choices for one pair of drafts, not
independent judgments. Nothing was regraded. This does not establish a
minimum sample size, judge repeatability, reader preference or a better blend.

Run `python evaluation-results/hbq-chapter-sampling-v1/analyze.py` from
the repository root to regenerate [aggregate.json](aggregate.json).
Inputs are pinned after LF normalization. Calculations use the printed
scores, so final digits can differ from published totals. The output also
includes opening subsets and evenly spaced selections (endpoints included,
half steps rounded to the even zero-based index).
