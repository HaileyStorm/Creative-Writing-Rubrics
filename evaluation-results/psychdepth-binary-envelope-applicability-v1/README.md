# PsychDepth score-range applicability audit

This retrospective development analysis asks whether numerically separated
score ranges also use the same set of applicable rubric criteria. It uses 51
previously scored stories from ten prompts, giving 110 within-prompt pairs.
The previously opened reference ratings are not used in this audit.

The opt-in binary-resolution diagnostic produces non-overlapping ranges for
104 pairs. This calculation treats every unanswered criterion as eventually
resolved to yes or no, while keeping existing verdicts and applicability fixed.
Of those 104 pairs, **103 differ in which domain or penalty criteria were
marked applicable**; only one has matching saved applicability. Across all
110 pairs, the number of differing applicability flags ranges from zero to
19, with a median of seven.

For those 104 pairs, the existing `strict_interval_comparison_v1` API reports
103 as `INCOMPARABLE` because the report scoring contexts differ. It reports
one `LEFT_ABOVE` using the historical saved intervals. The existing API does
not consume the separate binary-resolution ranges; this is a parallel
report-level check, not a validation of a new pairwise decision policy.

This is a selected, previously exposed development cohort. Different
applicability changes scoring denominators; matching flags alone would still
not establish identical prompt, evidence, source, weights or other context.
The conditional ranges do not cover an unanswered criterion later becoming
not applicable, model or human uncertainty, or a change in an existing verdict.
The result does not establish a quality ranking, human alignment, independent
validation or candidate promotion. Stories, prompts and pairs are dependent.

## Reproduction

With CWR at commit `129ad33455861007afc1b0d23ebab20b91e11794` and the private,
previously frozen score files available locally, run:

```text
python reproduce.py <private-frozen-envelope.json> <private-study-root>
```

The script checks the exact frozen-envelope SHA-256 and each score-file hash,
checks domain/penalty membership and runs the existing comparison API. It
expects scores at `case-NNN/cwr-run/score.json` below the study root. It emits
aggregate counts only. The private freeze and case scores are not redistributed;
their original checkpoint binding and envelope-generation code remain in the
local research record. The script does not independently reauthenticate the
original model execution or reproduce provider receipts.

The source-bound result is in [summary.json](summary.json). The related
[reader-comparison report](../hbq-psychdepth-reader-comparison-v1/) covers a
different question and its own cohort and exposure limits.
