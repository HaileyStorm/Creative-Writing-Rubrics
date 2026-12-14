# Common-assessed criteria: PsychDepth development exploration

This post-hoc analysis asks whether restricting a comparison to criteria
assessed on **both** stories changes the result. It uses the previously opened
51-story, ten-prompt development panel: 110 within-prompt pairs and five
existing readers. The [applicability audit](../psychdepth-binary-envelope-applicability-v1/)
found that most original report pairs differed in which criteria were applicable.

For each pair, this exploratory projection keeps domain and penalty criteria
with a saved YES or NO in both reports. It normalizes the retained weights
within each domain, redistributes domain points among nonempty domains, and
uses the retained penalty criteria with their original group caps. The
four-level holistic ladder is included only if all four thresholds were
assessed in both reports. It uses the **displayed rounded weights and effective
states** from the saved reports; no criterion is rejudged.

All 110 pairs had usable support. Each retained all scoring groups and the
complete holistic ladder. The unweighted fraction of scored criterion
occurrences retained ranged from 78.3% to 93.2%, with median 85.1%. The
projection changed three pair directions compared with the original scalar
scores.

Against the same 550 reader–pair slots, the original score directions matched
281, opposed 240 and met 29 reader ties. The common-assessed directions
matched 275, opposed 246 and met the same 29 ties. This particular projection
does **not** improve agreement in this sample. Reader composites are differences
of existing ratings, not direct pairwise preference votes; pairs share stories,
prompts and readers and are not independent observations.

These are development data whose outcomes and references were already opened.
Applicability is itself judged by the model, the retained criteria can differ
for every pair, and pair-specific results need not produce a transitive global
ranking. The analysis changes the construct; it is not an updated original
score, a validated comparator, independent human confirmation, or grounds to
promote a rubric or weight change.

## Reproduction

`summary.json` contains aggregate counts only. `pair_projection.py` contains
the same projection function used locally and can run on two compatible saved
score reports:

```text
python pair_projection.py <left-score.json> <right-score.json>
```

The script is a research prototype for this report format and its four-level
holistic module. It verifies the two saved scoring-group structures and
displayed weights, and requires both inputs to be scored with valid hard gates.
It reports a pair direction and support counts, not a revised score. It does
not independently establish matching prompts, evidence, judge settings or
source provenance. The original scores, verdicts, reference ratings and prose
remain private. The public pair script reproduces the pair projection; the
aggregate reader join depends on the retained private source and was not
independently authenticated against provider execution.
