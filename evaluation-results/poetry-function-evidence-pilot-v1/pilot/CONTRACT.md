# Poetry observation/function pilot: prospective diagnostic contract revision 02

Status: preparation only. No grading, provider contact, human labels, original
poem text or live-study output has been used. This is a new synthetic diagnostic,
not a human-alignment experiment, full CWR evaluation or promotion candidate.

## Mechanism and boundary

The hypothesis is that an instruction explicitly separating observable poetic
devices from a text-supported reading of their function can reduce unsupported
functional assertions without suppressing legitimate quietness or ambiguity.
Recurrence is observable; purposeful effect is an interpretation that needs
source support, not proof of the author's mental intention. Neither an absence
of conspicuous repetition nor an unstated purpose entails failure or inability
to assess. The test does not preassign literary quality or gold YES/NO labels.

Source basis: current worklog12724 and13094 record source-grounded agent reviews
finding valid quotations but contestable functional inferences;12660/12662 and
12835 record saturation and score mechanics on an exposed development cohort.
These support a hypothesis, not an established semantic error or its prevalence.
Existing six-case contrasts had confounded sound/diction changes. This pilot
uses entirely new AI-authored text and changes line breaks only within each pair.
It is a presentation intervention; it cannot isolate a change in acoustic words.

## Exact future experiment

Four families, two variants each, two instruction arms and two registered repeats
give32 planned judging responses. Each asks the same three native questions:
sound, rhythm and lineation from form.poetry.general_poetry. There are48 planned
leaf responses per arm,96 total. Every pair has identical ordered whitespace
tokens and punctuation. Families03/04 are quiet/ambiguous controls, not mandated
positive judgments. Line breaks may have legitimate different effects in both
variants; no arbitrary variant is designated aesthetically better.

The baseline is a named question-only pilot instruction, not the complete
canonical production prompt. The treatment appends one evidence-inspection
instruction. Both use exactly the same leaf text, pass answer, four states,
question order, common scope, response schema and source text. No weights,
activation, scoring defaults or canonical artifacts change. No total score is
computed. Exact stimuli, prompts, schema, block order and hashes are frozen by
prepare.py before any future model output in this stage.

The additive treatment is longer and may change attention or diligence. This
two-arm design tests the whole instruction package. Even a positive screen
cannot uniquely attribute an effect to observation/function separation rather
than extra instruction, attention or effort. No attention-matched causal control
is claimed; isolating that mechanism would require a separate prospective study.

Blocks are family/variant/repeat. Their order uses the fixed declared seed;
within blocks the two arms are counterbalanced8/8 first. Separate requests have
no shared conversational history. Two planned repeats are distinct samples, not
retries or replacements. The model is literally gpt-6.1-sol, effort high, tools
off, serial concurrency1, cwr_no_retry. No fallback model, repair resubmission,
automatic suffix after failure, or outcome-adaptive sample expansion is allowed.

## Frozen analysis and falsification

Preserve all32 planned positions and all96 leaf slots. Report every native state,
missing/invalid response, quote-grounding failure and declared repeat separately.
Use a source-grounded agent reviewer with arm/condition labels and counterpart
outputs withheld; exact phrasing may reveal the arm, so masking is partial.
The reviewer is not a human labeler and may return unresolved.

For each slot, atomize ALL substantive functional claims in the explanation.
Record each claim's exact explanation span, claimed observable phenomenon,
claimed function, quoted/source span, and classification: clear_support,
qualified_plausible, unsupported_or_contradicted, or unresolved. Do not choose
one dominant or favorable claim, merge away a contradiction, or treat multiple
claims as independent observations. A slot is unsupported if ANY substantive
claim is unsupported. A slot without known unsupported claims but with any
unresolved claim stays unknown. Missing outputs stay unknown. A slot with no
substantive functional claim is no_effect_claim, not automatically an error.
Unsupported requires a specific source contradiction or an unwarranted factual
assertion, not merely a contestable aesthetic reading. Qualified_plausible must
still connect a concrete phenomenon and role to the text; adding "perhaps" to
an ungrounded claim is not a supported replacement.
Also record exact quotation validity and flags for (a) recurrence alone being
treated as proof of function, (b) requiring announced author intent or an overt
device, (c) treating quietness/ambiguity as inherently defective, and (d) claiming
no effect when the supplied text is genuinely insufficient to decide.

Primary contrast: candidate-minus-baseline unsupported/contradicted functional
assertion count over the fixed48 slots per arm, with per-family paired counts.
Missing or unresolved slots remain unknown: report observed counts and worst-case
completion ranges over48, never a favorable complete-case rate. Report quote
failures and the four source/semantics flags on the same denominator. Report
the source-supported versus qualified-plausible categories separately.

All48 planned leaf slots per arm are fixed claim opportunities, independently
of the returned state or whether the model supplies a claim. Report the number
with any substantive claim, no_effect_claim, at least one supported/qualified
claim, all claims supported/qualified, any unsupported claim and any unresolved
claim. Report these counts by native state too, especially YES with no functional
claim or with unresolved/unsupported claims. These overlapping categories are
not a partition and do not create new observations. Do not improve a denominator
by removing silent, missing, uncertain or unfavorable slots.

For each matched family/variant/repeat/leaf slot, a supported replacement means
the baseline contains an unsupported functional assertion, while the candidate
provides at least one source-supported or concretely qualified plausible
functional reading responsive to the same question, with NO unsupported or
unresolved functional claims. Its quotations must be valid. Record the atomic
before/after evidence. Silence, generic hedging, a bare unchanged YES, or merely
dropping the disputed claim is not a supported replacement. No actual function
is forced when the text does not support one; such a legitimate uncertainty or
silence is reported as a tradeoff rather than an improvement under this rule.

Secondary contrasts: all four-state cross-tabs by leaf, family and registered
repeat; within-pair direction/invariance of states and explanations; change in
YES, CA and NA counts, especially controls03/04; and repeat disagreements. None
is a human correctness rate or an independent sample-size claim. No significance
test, confidence interval, endpoint pooling or rank/score statistic is supplied.

The pilot provides a reason to pursue this whole instruction package only if
at least one family shows fewer unsupported slots AND at least one matched-slot
supported replacement in BOTH registered repeats, no family shows more
unsupported slots in either repeat, and no new quietness/ambiguity/forced-intent
flag appears. No reduction credited to silence or claim omission may supply the
required supported replacement. Report claim-opportunity coverage regardless.
If missing/unresolved reviews could change this conclusion, it is INCONCLUSIVE.
If the apparent benefit comes with more CA/NA or fewer YES overall, report the
tradeoff and classify it INCONCLUSIVE for functional-discrimination improvement;
do not force effects or convert uncertainty into NO to pass the rule. Likewise,
if any reduction in unsupported slots is achieved only by selective silence,
generic hedging or reduced functional-claim coverage, classify the apparent
benefit TRADEOFF/INCONCLUSIVE; an unchanged YES without a supported functional
replacement is not success. Report mixed replacement/silence outcomes separately
and make no positive package finding when their interpretation is unresolved.
Otherwise report NO_CLEAR_MECHANISM or COUNTEREVIDENCE as appropriate. These are
diagnostic continuation rules, never promotion or release thresholds.

## When future grading becomes eligible

Before the first call, the owner reviews exact source/stimulus realization and
instruction symmetry, adopts the saved32-position plan under a fresh owned
scope, and binds the actual native wrapper/schema/prompt bytes to these hashes.
The prepared schema is not by itself an implemented or qualified native adapter.
Verify the current authorized account, effective literal model/effort/tools-off,
capacity and stop controls through the existing owner path. Existing held lanes
are neither reused nor released. No activation or capacity authority is created
by this contract. Stop on any ambiguous, rejected, missing or invalid attempt;
retain original handles and artifacts, do not resend or fill the missing slot.

After valid terminal closure, independently verify original bytes and quote
bindings, then perform the fixed agent review and contrasts above. Preserve
partial runs with all planned denominators. No human targets are needed. A
successful synthetic mechanism screen would still require a separately frozen,
appropriate human-reference comparison before any expert/nonexpert alignment,
full-score or promotion claim.
