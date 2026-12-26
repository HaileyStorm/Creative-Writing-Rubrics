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

## Does the disagreement survive matching the questions?

**Yes, even when every question counts once.** The rewrite gained eight
YES answers on the whole work but lost 27 across the six chapters on
exactly the same 182 questions. These are net counts, not score points.
The six chapter comparisons are different contexts, not repeat gradings.

| Scope | NO → YES | YES → NO | Net YES | Net on core and craft only |
|---|---:|---:|---:|---:|
| Whole work | 12 | 4 | +8 | +4 |
| Chapter 1 | 9 | 9 | 0 | 0 |
| Chapter 2 | 3 | 7 | −4 | −4 |
| Chapter 3 | 3 | 6 | −3 | +1 |
| Chapter 4 | 1 | 8 | −7 | −7 |
| Chapter 5 | 0 | 5 | −5 | −4 |
| Chapter 6 | 2 | 10 | −8 | −8 |

Of the 12 whole-work changes to YES, only two also gained more YES
answers than they lost across chapters. Five broke even and five went
the other way. Three of those five concern repetition (beats, dialogue,
semantic repetition). All three switched to NO in chapter 3 but to YES
for the whole draft. Voice suitability moved to YES overall and to NO
in chapters 1 and 6. Those chapters are useful places to check the
rewrite; the verdicts alone cannot identify the passages or prove an error.

The [published verdicts](../gray-blood-ch1-6/README.md) contain 255
distinct question IDs. Of these, 43 were absent from at least one of
14 banks. A further 30 had an unassessed or inapplicable answer somewhere.
Of the remaining 182, 48 changed in at least one scope. Restricting to
154 fully assessed core and craft questions excludes penalties, scope and
form questions; the direction still differs (+4 overall, −22 across
chapters). Matching IDs cannot equalize the meaning of a question applied
to different spans. Neither count is a recommended scoring rule.

Run `python -B evaluation-results/hbq-chapter-sampling-v1/scope.py` from
the source root to reproduce [all changes](scope.json). An independent
set comparison verified all 1,274 transitions, including unchanged answers.
No human draft preference or same-context repeat is available here.

## What could an editor tell before grading the rest?

The opening two chapters favored the rewrite by 0.80 points.
**A loss of just 0.40 points per remaining chapter would erase that
lead.** After five chapters, the rewrite trailed by 1.89 points and
needed a 9.45-point gain in the last chapter to tie.

| Opening chapters scored | Rewrite minus original | Remaining mean difference needed to tie | Full mean bounds allowing omitted scores |
|---:|---:|---:|---:|
| 1 | +1.12 | −0.22 | −83.44 to +83.61 |
| 2 | +0.80 | −0.40 | −66.75 to +67.02 |
| 3 | −0.83 | +0.83 | −50.77 to +49.68 |
| 4 | −1.50 | +3.00 | −34.74 to +32.43 |
| 5 | −1.89 | +9.45 | −18.66 to +15.28 |
| 6 | −2.22 | — | −2.64 to −1.98 |

The threshold holds observed points fixed. The last column also lets
each observed score move within its printed bounds and each missing
score range from 0 to 100. It uses no scores from hidden chapters.
All 922 incomplete combinations allowed either direction, even though
the actual matched samples of three or more always favored the original.
There were 140 combinations with no shared chapter at all.

Run `python evaluation-results/hbq-chapter-sampling-v1/omission.py`
for the [results](omission.json), using the [chapter sensitivity helper](../../docs/benchmarking.md#how-much-could-omitted-chapters-change-the-comparison).
All 923 combinations contained the complete reports' interval.
A separate calculation summed each draft's exact fractional endpoints
before subtracting and checked the bounds and applicable tie thresholds.

Run `python evaluation-results/hbq-chapter-sampling-v1/analyze.py` from
the repository root to regenerate [aggregate.json](aggregate.json).
Inputs are pinned after LF normalization. Calculations use the printed
scores, so final digits can differ from published totals. The output also
includes opening subsets and evenly spaced selections (endpoints included,
half steps rounded to the even zero-based index).
