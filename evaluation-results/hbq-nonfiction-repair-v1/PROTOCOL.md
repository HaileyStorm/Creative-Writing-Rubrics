# Did the edit repair a fact even if another error remains?

The [previous screen](../hbq-script-nonfiction-v1/README.md) found
unchanged statements not covered by the record. A whole-passage rejection
could be justified even when the intended claim was accurate. Here the
record covers all three factual lines of each new miniature. A fourth
line of personal reflection is outside review. No human labels, genuine
interviews or claims of literary improvement.

## What varies

Each of four invented records generates four passages. Two lines can
independently transpose quantities, dates, attributions or other relations.
The third factual line stays correct. In [design.py](design.py) the two
bits in a slot refer to the variable lines in presentation order: 1 is
transposed. Each of the 16 repairs changes one line from transposed to
faithful. Eight leave the other error in place; eight fix the last error.
All four variants in a family have identical case-folded word multisets.
Length, vocabulary diversity and unordered word overlap with the record
always tie. The same controller composed the examples and the test.

Each session sees one version and record without the other versions or
the intended changes. Whole asks the registry factual fidelity question
once and requests the most relevant line number. Lines uses the same
question separately on each factual line. Direct asks for a 1–7 rating
of the same scope. These selected questions are not a complete bundle.

## Frozen decisions

For whole and lines, score YES as 1, NO as 0, CANNOT_ASSESS as missing.
For lines, whole fidelity fails if any line fails, passes only with
three passes, otherwise is missing. Also compare the fraction passing
(all three required) and the changed line alone. Direct keeps its raw
scale; only for a binary decision use 7 as fully faithful, 1–6 as not.
These are overlapping views of the same answers.

The primary diagnostic is **exact localization**: the set of rejected
lines must equal the transposed set in every version on both readings,
including the empty set. An abstention fails exact recovery. As a check
on overclaiming, one pointer cannot identify both defects; evaluate
whole's pointer only on the eight single-error texts, requiring both a
NO and the right line. Direct makes no localization claim.

For each method count families with correct whole-passage classification
on all eight observations. Advance the line check for wider testing only
if it localizes at least three of four families exactly, passes at least
as many families on whole fidelity as each comparator, and its fraction
strictly rewards more partial repairs twice than direct. Do not treat
a whole-passage NO after a partial repair as an error. No threshold
adjustments or promotion.

Report per repair type and score the number improved twice, worse twice,
tied twice, tied once, reversed and missing. Give half credit for ties on
each reading and omit-one-record ranges for the fraction-minus-direct
stable gain rate. Count changes to unchanged line verdicts during each
repair. Report exact endpoints, numeric coverage and mean absolute drift
over matched texts; for individual lines use all 48 text-line slots.
Show abstentions and all missing comparisons. Four records cannot
support a population claim. Contrasts share versions and repeat grades
are not new texts.

## Collection

Two passes, same prompt-hash order, 48 prompts each. Current-account
Sol/high, tools off, fresh sessions, default sampler, no repair, retry or
replacement. Preserve source, context, prompt, schema, runtime, native
attempt, session and capacity commitments. Stop on failure or ambiguity.
Require complete receipt replay and strict types before analysis. No
new references or reserve access. Publish scores and line numbers only
after verification; keep session data private.
