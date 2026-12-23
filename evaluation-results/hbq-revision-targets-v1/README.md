# Did each edit improve the issue its critic raised?

## Frozen question-specific diagnostic

Unlike the [blind overall comparison](../hbq-revision-triples-v1/README.md),
this evaluation exposes the original quotation and issue focus from each
critique. It hides the source arm, rubric identifiers and feedback bodies.
The editor saw the feedback body, not this metadata. Similar suggestions
can recur across arms. The questions can cue the judge to the edit;
this is a measure of target follow-through, not overall quality.

Use all 47 proposals (23 CWR, 24 generic) for the same 12 published AI
development drafts. Keep excerpts separate: the generic batch has the
[recorded exception](../cwr-ai-revision-utility-p5-v1/README.md).
Each request contains the brief, original, both edits and all three or
four proposals for that draft, ordered by hash of quote and focus.
Swap X/Y in a second session without changing question order. Counterbalance
the first arm within each form. These are order checks, not same-order
repeats. Do not use labels or outputs from the overall comparison.

[Design](design.py), SHA-256 of canonical plan:
`c3482be2766d3f3bc2b79f1bbcdde8a144c3e6da31f7b00197de5556ee6277be`. Run `python -B design.py`.
Use current ChatGPT GPT-6.1 Sol high, tools off, with no extra sampler
controls. Require 24 distinct locally verified sessions, exact prompts,
complete ordered question numbers and nonempty reasons. No retry, no
imputation or partial-panel decision. Do not open held-back drafts.

Primary: for each source arm count issues rated better than original in
**both** orders by its own edit only, other edit only, both or neither.
Keep any unclear edit comparison separate. For each clean root compute
the own-only minus other-only share for each source arm over all that
arm's proposed issues. Compare the two shares with equal root weights,
reporting omission of each root. This compares specificity of response,
not the inherent value of different issues. Report by form, clean and
full sets. Also show original opportunity versus already-works agreement,
edit label stability and repeated worsening. New defects outside a target
and preservation of voice belong to the separate overall diagnostic.
No human validation, preference claim or promotion follows.
