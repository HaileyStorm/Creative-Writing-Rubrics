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
