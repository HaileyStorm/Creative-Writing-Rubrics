# Four-state breakdown of the one-story batching study

The original [batching study](../README.md) reports exact agreement across
five runs. This supplementary analysis separates stable YES/NO judgments from
stable CANNOT_ASSESS and NOT_APPLICABLE results. It uses only the already
published verdicts for one story, the same 178 questions, two batch shapes,
and five runs per shape; it does not add judgments or human labels.

| State on all five runs | 24-leaf batches | One batch |
| --- | ---: | ---: |
| YES | 134 | 133 |
| NO | 6 | 12 |
| CANNOT_ASSESS | 4 | 11 |
| NOT_APPLICABLE | 6 | 4 |
| Any same state | 150 | 160 |

Thus 140/178 and 145/178 questions respectively had the same definite YES or
NO on all five runs. The original 150/178 and 160/178 all-state agreement
figures also include consistently unassessable or inapplicable questions.
Those states can be legitimate and their stability remains useful; it is not
the same measurement as a stable definite verdict.

For each question, all ten unordered pairs of the five repetitions give
1,780 within-arm question-pairs. Both results were definite on 1,545 pairs in
the 24-leaf arm and 1,537 in the single-batch arm. Of those, the verdicts
matched on 1,487 (96.25%) and 1,505 (97.92%), respectively. This conditional
calculation excludes pairs with either non-definite state; it does not score
whether the definite verdict was correct. For an additional descriptive
cross-arm view, all 25 combinations of the two arms' five runs give 4,450
question-pairs: 3,847 are jointly definite and 3,719 of those match. The full
four-state matrices and denominators are in [aggregate.json](aggregate.json).

The within-arm matrices use the earlier and later run indices as rows and
columns; each unordered pair is counted once. The cross-arm matrix uses the
24-leaf state as the row and the one-batch state as the column. Run indices do
not establish a matched experiment or a causal transition. The many pairs
reuse the same questions and runs, the distribution is heavily YES, and all
data concern one story and one historical judge/configuration. These are
descriptive counts, not independent samples, human validity, or a general claim
that either batch shape is better. The study's original quote-validation and
provenance limitations still apply.

## Reproduce

From the repository root:

```powershell
python evaluation-results/the-part-that-arrives-first-repeatability/four-state-repeatability-v1/analyze.py evaluation-results/the-part-that-arrives-first-repeatability/results/leaf-repeatability.json
```

The script checks the exact published leaf-table hash, checks each of the ten
verdict files against the published manifest, and compares all question IDs
and states to the table before calculating the aggregates. This checks
consistency of the published files, not native-provider authenticity.
