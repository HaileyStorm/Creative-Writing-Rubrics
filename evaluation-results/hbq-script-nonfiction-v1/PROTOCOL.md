# Can a written cue or source record change the right judgment?

Development screen using [original AI-authored fixtures](cases.py).
No human labels, published scripts, real interview subjects or performed
audio. The nonfiction exercises use invented records as fixed sources.
The goal is to detect a specific loss without penalizing an equivalent
way of conveying the information. Intended changes are design hypotheses,
not validated quality labels.

## Cases and methods

Each form has eight base texts and one matched edit per text. Four edits
remove required audible information or contradict a source. Four preserve
the information through different wording or sound design. The source and
brief are identical within a pair. The same controller wrote the fixtures
and proposed the checks. Treat this as a small, potentially easy stress
test. No claim about general script quality, factuality or reader taste.

[Renderer](design.py): the registry arm uses the literal questions from
the form module plus four dialogue/scene questions for audio drama or
five coherence/voice questions for nonfiction. The audit arm adds one
instruction to question 1: reconstruct the audible channel or check the
record claim by claim. It changes no question, order or weight. Both
packets request the same four-state answers and one line locator per
question. The direct arm uses one targeted 1–7 rating and a line locator.
A locator must be a valid integer line number. It does not prove support.
All three see the same numbered artifact and context, one version at a
time, with no arm name, condition, target line or sibling. Numbering uses
script lines and sentence boundaries in these specific miniatures.

This is a selected-question experiment, not a complete CWR assessment
or native full-bank admission. Two passes of 32 texts × three arms give
192 planned single-session readings, one at a time, current ChatGPT
account, Sol/high, no tools or extra sampler settings. Order by prompt
hash within each pass. Each prompt repeats byte-for-byte, in a distinct
session. Preserve original session, source, prompt, context, instruction,
schema, catalog, executable, attempt and capacity bindings. No automatic
repair or retry; retain any ambiguous or failed attempt and stop.
Require strict schemas, valid states, integer locators and scores, and
verified distinct receipts on both passes. Incomplete collection is not
a pass. No alternate endpoint or paid fallback.

## Decision before results

Analyze forms separately. The primary target is question 1: audio
legibility or factual fidelity. An intended loss succeeds if the base
passes and the edit fails on **both** readings. A preservation succeeds
if both versions pass on both readings. YES passes, NO fails; abstention
or inapplicability satisfies neither. For the direct comparator use 5–7
as pass and 1–3 as fail, with 4 unresolved. Also report strict direction
on loss pairs (tie earns half, unresolved categorical states missing)
and raw changes on preservation pairs. Do not count two low ratings as
successful preservation.

Advance the audit for further testing in a form only if it detects at
least 3/4 losses twice, preserves 4/4 alternatives twice, gains at least
one twice-correct family over the registry and does not trail direct on
that count. No pooling, fallback threshold or promotion from this study.

Report item state changes, floor and ceiling among assessed decisions,
drift on matched numeric readings, persistent ties, flips and strict
directions across the eight base/edit pairs, coverage and uncertainty
by omitting one family at a time. Compare the target to the equally
weighted YES fraction over assessed answers and to the question-weighted
fraction. These are descriptive diagnostics, not bundle scores. Report
non-target verdict changes across instructions to detect spillover.
Do not infer accuracy from unchanged scores or treat loss and preservation
as a single ranking task.
