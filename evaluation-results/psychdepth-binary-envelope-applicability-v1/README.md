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

## Could a small set of questions explain the mismatches?

No single set of six questions accounts for all the applicability
differences in more than **21 of 110 pairs**, including the one pair
that already matched. The mismatches span 25 questions in 104 distinct
patterns. This limits what a small wording repair could accomplish if
all other answers stayed fixed.

| Maximum questions allowed to change | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Best single set for the panel | 1 | 3 | 6 | 11 | 14 | 17 | 21 |
| Choosing a different set for every pair | 1 | 8 | 15 | 25 | 34 | 48 | 54 |

These are optimistic counts, not a proposed scoring rule. Each pair
counts only if every differing applicability flag falls in the allowed
set. Even allowing a different set per pair leaves 56 pairs with more
than six differences. A change to a shared instruction could affect many
questions at once and is not covered by this bound. Differences can be
legitimate. Removing them would not establish human alignment, and the
[common-assessed projection](../psychdepth-common-assessed-development-v1/README.md)
already lost reader agreement on this panel.

For the [aggregate](mismatch-budget.json), run
`python -B mismatch_budget.py <private-frozen-envelope.json> <private-study-root>`
with the inputs below. The program enumerates unions of mismatch sets;
an independent enumeration of every subset of up to six of the 25
questions reproduced all seven maxima. No reader ratings enter the count.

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
