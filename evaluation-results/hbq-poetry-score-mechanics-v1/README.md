# Why eleven poetry scores were compressed

In an exposed development sample of 11 poems, nine saved CWR scores were
exactly 98.0. The other two were 88.8165 and 100.0. The nine tied poems also
had identical saved ratios in all eight scoring domains. On these saved ratios,
changing fixed domain weights cannot split that tie.

This finding helps narrow a proposed fix: reweighting domains alone cannot
recover distinctions absent from their recorded domain ratios. It does not
show why the judge produced those ratios or whether any individual judgment
was wrong.

## What the saved records show

The 11 cases are the completed portion of a 12-poem on006648 development
cohort; one failed case remains excluded. The source analysis bound the saved
model reports and verdicts, not new judgments or new human ratings. Across
95 configured criterion IDs, 56 had YES recorded on every poem. All 11 received
full observed points in the image, sound, form, and mechanics domains. The task
domain also received all 10 observed points despite 0.5769 coverage: the
historical observed ratio uses assessed weight, while the reported lower bound
includes unassessed applicable weight. No hard gates were configured.

Among the 84 scored criteria, 71 had the same state in all 11 records: 56
were always YES, eight always CANNOT_ASSESS, and seven always NOT_APPLICABLE.
Of the remaining 13, seven varied between YES and NO, while six varied between
YES and NOT_APPLICABLE. These are recorded state patterns, not evidence that
the uniform judgments were correct or incorrect. Applicability changes can
alter score denominators, and YES on a penalty check has its own meaning; the
counts are not 13 independent measures of quality. The other 11 configured
criteria were supplemental and are outside this 84-criterion breakdown.

| Saved or hypothetical view | Distinct values | Tied pairs | Changed pairwise orders or ties |
| --- | ---: | ---: | ---: |
| Saved observed score | 3 | 36 of 55 | Reference |
| Saved lower bound | 3 | 36 of 55 | 0 |
| Equal domain weights | 3 | 36 of 55 | 0 |
| Remove task domain and renormalize | 3 | 36 of 55 | 0 |
| Holistic domain only | 3 | 36 of 55 | 0 |

The alternatives are post-hoc arithmetic views of saved, rounded reports, not
newly admitted scores. The source analysis found three domain-ratio vectors
with group sizes 9, 1, and 1; the vectors follow componentwise dominance in the
saved score order. For those fixed vectors, nonnegative domain weights cannot
reverse a strict ordering or split the nine-way tie, although zero weights can
merge groups. This deduction does not cover different leaf weights,
applicability, nonlinear scoring, changed judgments, or newly evaluated poems.

The related [reader-appeal comparison](../hbq-poetry-reader-alignment-v1/README.md)
reported weak and uncertain alignment on the same selected development sample.
These score mechanics do not establish a causal explanation for that comparison.
The sample is small and exposed; it does not support generalization, a human
validation claim, or rubric promotion. Semantic review of individual criteria
and fresh matched evidence are needed before selecting a scoring change.

## Reproduction

`summarize.py` checks the SHA-256 of the retained local aggregate and extracts
the table and vector-geometry fields. The aggregate and underlying private
records are not included, so this public report alone cannot independently
reproduce the original decomposition or authenticate the model calls.

```text
python summarize.py --aggregate <local-aggregate-v1.json>
```

The underlying aggregate was produced by a separate source-bound,
provider-free decomposition of saved scores, verdicts and run records. This
publication includes no poem text, individual ratings or individual model
verdicts.
