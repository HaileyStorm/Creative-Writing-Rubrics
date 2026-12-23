# How often does a review flag recur?

On one complete short story, the judge agreed with itself on **95.2% of all question pairs** in the 32-question batch study. But a question marked NO in one run received NO in another just **71.1%** of the time. A writer deciding what to revisit faces more uncertainty than the first number suggests.

Here a flag means a raw NO, the first category shown by the [editorial findings view](../../docs/judging.md). It is a reason to inspect the question, not a verified defect. The count includes supplemental questions. It says nothing about agreement on the explanation, quotation, remedy or literary merit. CANNOT_ASSESS and NOT_APPLICABLE are distinct outcomes, not negative judgments.

## Same story, separate runs

The [initial batching study](../the-part-that-arrives-first-repeatability/README.md) and [established-rubric v4](../the-part-that-arrives-first-repeatability/established-v4/README.md) each used five GPT-5.6 Sol/high runs per arm on *The Part That Arrives First*. All three arms have the same 178 question IDs. Each supplies 1,780 unordered comparisons, ten per question.

| Arm | Four-state agreement | NO labels / 890 | Flagged at least once / all five | NO recurrence | Pooled list overlap |
|---|---:|---:|---:|---:|---:|
| Initial, 24 per batch | 92.1% | 71 | 20 / 6 | 78.2% | 64.2% |
| Initial, single batch | 95.2% | 82 | 21 / 12 | 88.4% | 79.2% |
| Established v4, 32 per batch | 95.2% | 57 | 18 / 5 | 71.1% | 55.1% |

Count a question pair with two NOs as B and a pair with exactly one NO as D. Recurrence is 2B/(2B+D), treating either run as the starting point. Pooled list overlap is B/(B+D), the ratio of summed intersections to summed unions, not the average of individual list ratios. In the 32-question arm, B=81 and D=66. Of those 66 differences, 64 were NO versus YES and two were NO versus NOT_APPLICABLE. Thus the gap is mostly a change in definite judgment.

## What should a writer keep from two readings?

**Inspect shared criticisms first, but keep the disagreements visible.** In the
32-question arm, a third reading repeated 195 of 243 shared flags (80.2%).
It also repeated 96 of 198 flags raised by just one reading (48.5%). Showing
only shared flags would have hidden 147 of 342 third-reading NOs: 96 flagged
once and another 51 flagged by neither of the two readings.

For each question, select two of five runs, then compare with one of the three
remaining runs. “Third” means held out, not later in time. The 30 choices
reuse the same five readings. Each recurrence column conditions on the first
two readings; the last column instead asks how much of the third list survives.

| Study | Third NO given two NOs | Third NO given exactly one NO | Third list covered by shared flags |
|---|---:|---:|---:|
| Initial, 24 per batch | 273/333 (82.0%) | 120/186 (64.5%) | 64.1% |
| Initial, single batch | 408/435 (93.8%) | 54/114 (47.4%) | 82.9% |
| Established v4, 32 per batch | 195/243 (80.2%) | 96/198 (48.5%) | 57.0% |
| Historical HBQ 1.0.0, six stories | 94.3–96.2% | 44.4–67.1% | 86.9–88.7% |
| Historical HBQ 1.2.1, five stories | 95.9–97.2% | 47.3–68.7% | 90.5–91.7% |

The last two rows are **outer bounds from public counts**, not confidence
intervals. Even the lowest possible pooled recurrence for shared flags exceeds
the upper bound for single flags in each cohort. This does not prove the
ordering for every story, validate the criticisms, or measure revision gains.
Exactly one NO includes splits with NOT_APPLICABLE or CANNOT_ASSESS as well
as YES; those states do not mean the same thing.

For each historical item, count questions with exactly 0 through 5 NOs.
Keep the reported count of stable NOs, total NOs (L), and NO/NO pairs (B).
At least the questions with both YES and NO and at most all changing questions
have 1–4 NOs. Enumerate integer histograms consistent with those constraints.
Other state-specific constraints are relaxed, so endpoints need not be
attainable. Sum the per-item minima and maxima of the number of all-NO
triples (T). Each such triple gives three shared flags with a held-out NO.
For exactly one flag, each triple containing two NOs has two choices of
held-out NO, giving 2(3B − 3T) hits. Each NO is held out six times, so shared
coverage is 3T/(6L). The first three rows also have a direct sequence recount.

[Paired counts](paired.json) · [Reproducer](paired.py). Run
`python -B evaluation-results/hbq-review-flag-repeatability-20261223/paired.py paired-output.json`
from the repository root with a fresh output path. No private labels needed.

## Does a two-of-three rule help?

Select a flag if at least two of three runs say NO. Compare that list to a fourth run excluded from selection. For the one-run baseline, compare one run to a different run. Each rule yields 20 equally weighted choices of selection set and comparison run, exhausting the available splits. The other states never count as NO; an unassessed result does not turn into YES. The comparison run is another model output, not ground truth.

| Arm | Average flags, single → vote | Selected flags recurring, single → vote | Comparison-run NOs retained, single → vote |
|---|---:|---:|---:|
| 24 per batch | 14.2 → 15.1 | 78.2% → 82.8% | 78.2% → 88.0% |
| Single batch | 16.4 → 16.3 | 88.4% → 93.3% | 88.4% → 92.7% |
| 32 per batch | 11.4 → 11.3 | 71.1% → 73.5% | 71.1% → 72.8% |

The vote did not simply shorten every list. In the 24-question arm, flags appearing three or four times outnumbered one-off flags, so the average list grew. In the 32-question arm, 60 of 226 selected flags across splits were YES in the comparison run. Requiring three readings is not justified by this result alone.

For a different comparison arm, every source run or source triple was paired with each of the five target runs (25 or 50 splits). All six directed comparisons had higher recurrence after voting, by only 1.0–3.8 percentage points. For instance, single-batch flags recurred in the 32-question study 55.4% of the time, rising to 56.4% after voting. The reverse direction went from 79.6% to 81.2%. The difference reflects unequal list sizes. The two studies differ in more than batching; this does not identify a batch-size effect.

## Is low flag recurrence universal?

No. The [historical short-story panel](../hbq-historical-leaf-repeatability-v1/README.md) had much more frequent NOs. Its published four-state tables allow the single-run count but do not supply the per-question sequences needed here for voting.

| Historical cohort | Items / prompt groups | NO labels | Four-state agreement | NO recurrence | Range by item |
|---|---:|---:|---:|---:|---:|
| HBQ 1.0.0 | 6 / 6 | 3,329 / 5,370 | 88.1% | 92.1% | 82.5–94.1% |
| HBQ 1.2.1 | 5 / 4 | 3,218 / 4,475 | 90.5% | 94.3% | 88.1–96.8% |

Flag prevalence, stories, prompts and rubric versions differ. The comparison illustrates why to report both prevalence and recurrence; it does not identify a version effect. The splits share the same runs and questions. They are a finite recount, not independent samples for population intervals. This is historical intra-judge evidence, not a current-runtime trial, independent validation, or evidence that acting on a flag improves a draft.

[Aggregate](aggregate.json) · [Reproducer](analyze.py). The script verifies the three published input hashes, question membership and per-item cross-tab totals. From the repository root, with Python 3.10 or later and a fresh output path:

```text
python evaluation-results/hbq-review-flag-repeatability-20261223/analyze.py new-aggregate.json
```

No private files, human ratings or new model calls are needed.
