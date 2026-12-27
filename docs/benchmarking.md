# Benchmarking with HBQ-RS

For two grading passes with reader scores, [compare repeated rankings](repeat_rank_diagnostic.md)
to separate persistent correct orders, persistent mistakes, ties and
reversals. Report score drift and endpoint counts on the same items.

When judging or rendering prompts, a warning on stderr identifies artifacts or
contexts containing replacement characters (U+FFFD) or control characters other
than tabs and line endings. This
includes long-form source texts and briefs, including during a dry run. These
can be intentional or can indicate an encoding or rendering problem; check the
source and intended presentation. The warning does not block a run, establish
the correct encoding, or alter input text or scores. Preserve frozen historical
inputs and requests rather than silently repairing or rerunning them.

`render-judge --output` and redirected standard output write the generated
UTF-8 prompt bytes using the
same artifact, context and instruction decoding as a new judge run: an
initial UTF-8 byte-order mark is removed and other line endings are retained.
This is a preview for the supplied options and questions, not proof of a
later dispatched prompt, which may use different batches or retry feedback.

Long-form `--driving-prompt-file` and batch `driving_prompt_file` are a
separate input path: they decode UTF-8 with an optional byte-order mark and
normalize CRLF and CR line endings to LF before building the route request.
The long-form run binds the resulting prompt text, so a hash of the original
file bytes is not necessarily its prompt-text hash. This differs from the
manuscript and brief readers above. Preserve historical inputs and resume
configuration; do not silently reformat an already started study.

Use the stack as a *structured* judge, not as a single scalar disguised as truth.

## Read a score report

- **Canonical score:** the deterministic result for the artifact at the scope actually judged. A manuscript score is not reconstructed from chapter or scene scores; those remain diagnostic children unless a separately saved composite profile is explicitly reported.
- **Controls:** `hard_gate_status` reports objective eligibility separately from quality. `VALID` means no hard gate is `NO` or `CANNOT_ASSESS`; it also occurs when there are no hard gates or all are `NOT_APPLICABLE`. Inspect `hard_gates` to see whether any were assessed: `VALID` alone does not establish that a gate was tested. Author preferences and weighted goals can affect score but not this status.

When a saved score supplies `hard_gates`, decision readiness and workflow
readiness check the recorded verdicts before reporting eligibility. A
`NO` requires `INVALID`, even alongside `CANNOT_ASSESS`. Otherwise any
`CANNOT_ASSESS` requires `UNRESOLVED`. An unsupported verdict or a
contradictory summary stops the read. This check cannot establish that
all expected gates were supplied. Older summaries without the list can
still be read for readiness; comparing report structures requires the list.
- **Coverage:** the weighted share of applicable point-bearing criteria resolved `YES` or `NO`. `NOT_APPLICABLE` leaves are excluded; `CANNOT_ASSESS` leaves reduce coverage rather than counting as failures.
- **Observed score:** the deterministic score from assessed applicable criteria after capped penalties. Report it with coverage and controls, never alone.
- **Bounds:** `lower` and `upper` describe the scorer's sensitivity to unresolved `CANNOT_ASSESS` criteria. They are not confidence intervals or error bars. In the historical scorer, a lower unassessed ladder threshold can suppress a higher `YES` before bounds are computed; resolving the lower threshold may restore that `YES` and produce a score above the reported upper bound. Do not treat these historical bounds as a guaranteed envelope of all resolved scores.

For YES/NO verdicts, a scalar evidence value without a length is reported and treated as missing evidence instead of crashing; the input file remains unchanged and the vote is retained. Other historical permissive input behavior is unchanged; use a strict import policy when evidence structure must be validated.

For an existing report, `python -m hbqrs.context_hints score.json` optionally
identifies unassessed audience/use and length/operation questions for which
known task context may be useful. It does not determine why a judge could not
assess a question: context may already have been supplied, and supplying more
may not resolve it. Do not invent a reader, purpose or constraint. This aid
does not change the score, verdicts or existing readiness output, and it does
not launch or repeat grading.

## Report the control fields

Every published score should include:

- `bundle_id` and bundle version
- `hard_gate_status` (`VALID` / `INVALID` / `UNRESOLVED`)
- `coverage` and `minimum_coverage`
- `status` (`SCORED` / `PROVISIONAL` / `INELIGIBLE` / `UNRESOLVED`)
- `final_score.lower` / `observed` / `upper`
- judge identity, prompt hashes, and whether order-swapped pairwise was used

A leaderboard that drops hard-gate failures into the quality average is lying about both eligibility and craft.

## Recommended protocol

1. Freeze the bundle and any dynamic task module before candidates are visible.
2. Grade independently. Do not condition later leaves on a desired ranking.
3. For close finalists, run `prompts/judge/PAIRWISE_FINALIST_PROMPT.md` twice with swapped order. Disagreement is a tie or an escalation, not a coin flip.
4. Attach judge meta-rubrics when you are measuring the *judge*:
   - `meta.judge_bias_and_calibration_control`
   - `op.select.judge_confidence_and_evidence_quality`
   - `op.select.rubric_application_quality`
5. For long work, follow `prompts/judge/LONG_FORM_PROTOCOL.md`. Never publish the mean of chapter scores as a manuscript score.

## Name the judge condition precisely

A model name is not a reproducible judge. Record the exact checkpoint or revision, quantization, serving runtime, prompt and schema versions, sampler settings, role, batch size, and polarity. Two roles using the same checkpoint are useful repeated conditions, but they are not an independent-model ensemble. Treat a later fine-tune or specialized checkpoint as a new condition.

Sampler settings belong to the task. A sampler that helps drafting may hurt grading or exact evidence transfer, so do not carry a creative-generation profile into judging without a separate calibration result. Model confidence is also diagnostic until it is calibrated against repeated decisions and external labels; it does not change canonical score or coverage by default.

For repeatability, report the paired denominator and each run's verdict counts
alongside raw agreement. When one verdict dominates, compare agreement with a
constant-verdict baseline; high agreement can otherwise be uninformative. Keep
`CANNOT_ASSESS` and `NOT_APPLICABLE` distinct from `NO`. Chance-adjusted measures
can also be unstable with concentrated verdicts or small samples. Repeated
criteria, texts, and judges are dependent observations, and repeatability alone
does not establish accuracy or agreement with human readers.

The experimental `hbqrs.repeatability.paired_response_envelope` rejects duplicate
JSON object keys by default, including differently escaped spellings of the
same key. Historical raw responses can be reconstructed with the explicit
`response_parse_policy="legacy_last_key_v1"` option, which retains the former
last-key behavior. Existing receipts and their hashes do not change. The v1
receipt binds the raw response hash and parsed output but does not record the
parse policy; retain the raw response and the caller's policy separately when
that distinction matters. This parser check does not prove native receipt
authenticity, model identity, or that a paired request actually swapped inputs.

## Confidence diagnostics

The permissive scorer reports out-of-range confidence and clamps it to 0–1, including integer values too large to convert to a float. This is input handling, not evidence that confidence is calibrated. Strict import policies may reject invalid input instead.

`report.confidence` remains for compatibility. It is the legacy domain-point-weighted mean across assessed domains, not an effective-leaf calculation.

Versioned score reports carry the optional `confidence_diagnostics` field. Unversioned `score.json` files remain v1 evidence; current runner surfaces leave those parents untouched and atomically write a hash-bound `score.v2.json` descendant. V2 reports secondary role diagnostics for `domain`, `hard_gate`, `penalty`, and `supplemental` leaves using effective leaf weights. They never change the canonical score, coverage, penalties, gates, bounds, or status. An empty or wholly unassessed role has `null` ratios and is rendered as **Not observed**.

The `cwr score` command emits v2 by default. Use `--report-version 1` only to independently reconstruct the semantics of an immutable runner-owned `score.json` parent; the explicit v1 path restores the same materialized weight-profile audit and does not claim byte-identical serialization or reinterpret v2 evidence as v1.

## Intervals and coverage

`CANNOT_ASSESS` contributes uncertainty to the reported interval. Historical ladder normalization can make that interval too narrow when an unassessed lower threshold suppresses a higher `YES`, as described above. The optional `uncertainty_preserving_ladder_v1` policy is a separate candidate, not the default or a proven universal bound. If coverage is below the bundle threshold, the result is `PROVISIONAL` and must not drive unattended acceptance. Missing modalities (no audio for an audio leaf) are `CANNOT_ASSESS`, not `NO`. Coverage is rounded to four decimals in the report; status uses the unrounded value, so an unusually small positive coverage can display as zero while meeting a smaller threshold.

For example, `synthetic_A` in the [scorer influence aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-scorer-verdict-influence-v1/aggregate.json) has a historical upper bound of 39.6799 when `core.holistic_artistic_success.threshold_1_functional` is unassessed. Resolving that one threshold as `YES` yields 41.6799. This is a mechanical counterexample, not an estimate of how often the issue occurs in practice.

For a benchmark comparing point-score directions, declare the eligibility
rule before inspecting the reference outcomes. A score report can contain a
numeric `final_score.observed` even when its status is `PROVISIONAL`,
`INELIGIBLE`, or `UNRESOLVED`. A comparison that requires scored outcomes
should count a pair as unavailable unless both reports are `SCORED`, both
hard gates are `VALID`, and both observed scores are present. Report the
excluded pairs and the planned denominator; do not turn them into ties or
zero scores. A separately labeled numeric-point sensitivity may include
provisional values while retaining their statuses and coverage.

Eligibility alone does not establish that two scores are comparable:
preserve their task, source, scoring and context differences. The existing
`interval_comparison` additionally checks report-visible compatibility and
requires separated bounds; it is not an authentication or quality guarantee.

### Inspect finite scorer completions

For a strictly admitted verdict bank with a manageable number of unassessed or
omitted questions, the optional completion-envelope module can rescore every
combination of `NO`, `YES` and `NOT_APPLICABLE` for score- or eligibility-
affecting questions while holding the other verdicts and task contract fixed:

```text
python -m hbqrs.scoring_completion_envelope prose.short_story verdicts.json --artifact-id STORY_ID
```

For new structured files, add `--input-policy unique_keys_finite_jsonl_lf_v2` to reject
duplicate keys and non-finite or non-JSON-compatible values in the verdict file
and any supplied task contract. For JSONL, this version separates records only on LF,
so valid literal Unicode separators inside strings are preserved; CRLF is accepted.
The previous `unique_keys_finite_v1` retains its historical `splitlines()` behavior
for replay. The output records the selected policy and exact file-byte hashes.
The default `historical_v1` parser preserves earlier command behavior; strict import admission alone does not detect keys discarded by that
parser. This option does not authenticate sources or validate evidence against
the artifact, and it does not apply to already-parsed Python API inputs.

The output keeps the historical score separately and reports the extrema of
the historical scorer's rounded results for the enumerated states. It does
not change the original verdicts or default score. Inputs must pass strict
import admission; conflicting compact-map question IDs are rejected in both
strict modes. Admission checks structure and declared evidence but does not
verify references or quotations against the source text. A missing question
is treated as unassessed, and the
calculation uses a synthetic scorer-only record for each of its possible
states; that record does not supply source evidence or an admitted judgment.
Unassessed supplemental questions are counted separately because the pinned
historical scorer excludes them from score and eligibility. Their individual
reports and issue lists may still differ. The calculation refuses an
unrecognized scorer implementation rather than assuming this property holds.

The number of combinations grows threefold per unknown. The default maximum
is 19,683 combinations; `--max-cases` can set a lower limit. The module declines
to return a numeric envelope when the requested case limit would be exceeded
or when any completion is not `SCORED`. In particular, an uncertain hard gate
may make some completions ineligible. A returned envelope is limited to the
specified scorer substitutions and fixed inputs; it is not a statistical
confidence interval, a calibration result, a human-alignment finding, a
guarantee about model uncertainty, or an unattended acceptance decision.
Consider applicability and the evidence for each criterion separately.

### Inspect guarded grouped completions

For a fully supplied verdict bank, the optional Python API
`hbqrs.scoring_grouped_completion.grouped_completion_envelope` can evaluate
independent scorer groups without enumerating every cross-group combination.
It requires strict v2 admission, a fixed assessed question in each domain,
valid fixed gates, distinct question IDs, and no subjective ladder crossing
domains. Unsupported inputs raise `ValueError`; use the finite enumerator when
its requirements and limits permit.

The default retains strict v2 admission for historical compatibility. For new
imports, pass `admission_policy="strict_import_v3"` to validate a supplied task
contract against the shipped schema before compilation. The result then includes
the admission policy and, when a contract is supplied, its schema digest. This
structural check does not establish that declared evidence is grounded in the
artifact.

The grouped method limits both assignments and assignment-count multiplied by
the number of selected questions. These are work estimates, not time guarantees.
Its extrema are fixed-input, scorer-only substitutions; they do not supply
evidence, new judgments, confidence intervals or human-validation claims.

### Inspect decision readiness

For two completed binary runs with frozen inputs, the optional Python API
`hbqrs.verified_pair_comparison.compare_verified_binary_runs` first uses the
offline run verifier on each run. It checks the shared task, context, scoring
configuration and scope-decision contents before reporting point order; changed
applicability, reused sessions and incompatible runs are kept separate. It also
reports the historical interval comparison, which has a different meaning from
point order. Two declared bundle matches use the distinct
`verified_binary_pair_point_order_declared_scope_v2` policy; reviewed-override
pairs retain v1, and mixed scope modes are incomparable. Its `interval_bounds_kind` identifies those historical bounds and
`interval_completion_envelope_guaranteed` is false: even strictly separated
historical intervals do not establish an order over every resolved verdict bank.
For separately bound direct-run task contracts, the optional
`hbqrs.verified_pair_completion.compare_verified_completion_runs` first checks
the verified pair's shared conditions, then strictly admits and evaluates each
original verdict bank against its own contract. It returns both finite completion
receipts and compares their bounds only when both are available; touching bounds
are inconclusive. The default cap is 243 assignments per bank, adjustable up to
19,683. Unsupported inputs raise; work-limit and non-scored completion cases
withhold the result. Completions vary each bank independently with all other
verdicts fixed, and do not establish shared evidence, human preference or provider
identity. This requires stable trusted local files, is not an atomic snapshot,
and supports the same direct-run scope as the verified-pair API.
This version supports task contracts with direct-run scope overrides and requires
stable, trusted local files. Saved provider and reviewer claims are not
independently authenticated, and local verification does not establish human
preference or literary correctness.

Before dispatch on a `full_judging` plan, the binary runner checks the
map against the manuscript hash and ordered unit inventory. It reconstructs
task references, binding instructions and completion rules for the whole
work or selected unit and checks the prompt inputs against them. For
example, a chapter must receive its own goals even if the whole-work
context was copied to the right filename and its hash recomputed.
Route-only plans have no generated contexts. Historical binary verification
alone does not establish that the instructions matched the plan.

For a saved whole-work or selected-unit `full_judging` run, the opt-in
`hbqrs.verified_longform_context.verify_longform_contexts` verifies the binary
run and applies those same context checks. The receipt identifies whole
works as `verified_longform_context_v1` and individual units as
`verified_longform_unit_context_v1`. It includes the scope proof and binary
verification details, including local paths. The check requires stable, trusted
files and is not an atomic snapshot. It does not establish that map summaries
are true, authenticate a provider or review, verify the preceding map-generation
passes, or compare two works. Verifying one unit does not verify its siblings.

Run the optional readiness tool on an existing local v1 or v2 score report:

```bash
python -m hbqrs.decision_readiness score.json --threshold 50
python -m hbqrs.decision_readiness score.json --explain-deductions
python -m hbqrs.decision_readiness left.json --compare right.json
python -m hbqrs.decision_readiness left.json --compare right.json --require-matching-coverage-policy
```

The tool reads saved reports without judging or rescoring. It preserves their
status, separates positive coverage from penalty assessment, and reports the
width of the unresolved score bounds. Positive coverage of 1 can coexist with
unassessed penalties; `SCORED` alone does not mean every applicable leaf was
assessed. `fully_assessed_point_score` requires valid hard gates, complete
positive and penalty assessment, `SCORED` status, and an observed score equal
to both bounds. When an observation and bounds are present, the observation
must lie inside the interval. A report with bounds but no observation can
still describe threshold uncertainty.

Use `--explain-deductions` on one report or with `--compare` to see the
base, total deduction, difference before the zero floor, final observation,
and each penalty module's deduction and NO question IDs. For example,
a base of 6 with 8 deducted gives a difference of −2 and a final zero.
The negative difference explains the display; it is not a new score.
Inspect those questions and their evidence before revising. A NO need
not have positive weight, and shared evidence need not mean separate defects.

The optional `deduction_trace.floor_state` distinguishes `CLIPPED`
(deductions exceed the base even allowing for four-place rounding),
`ZERO_WITHIN_ROUNDING` (the printed zero alone cannot establish clipping),
`ABOVE_FLOOR` and `UNOBSERVED`. It checks the recorded arithmetic,
not the judgments or eligibility. Missing observations stay null.
The option requires saved base, penalty total and module observations.
It leaves readiness and comparison decisions unchanged.

Each assessment section also lists `unassessed_items`: the saved question ID,
module ID and saved assessment weight for each `CANNOT_ASSESS` criterion, in report
order. Older reports without those IDs retain null identifiers. Use this trace
to locate the original criterion and evidence before deciding what information
is missing. It does not diagnose the cause, recommend an edit or change a verdict.
The listed weights are local assessment weights, not estimated score effects.

The threshold convention is inclusive (`score >= threshold`). `ROBUSTLY_MEETS`
means the lower bound meets it; `ROBUSTLY_BELOW` means the upper bound is below
it. An interval spanning the threshold is `UNRESOLVED`. This is a scalar-bounds
diagnostic: check eligibility and report status separately before acting.

The scorer rounds final score bounds to four decimal places before this
diagnostic reads them. Near a threshold, the rounded relation can differ from
a comparison using the scorer's unrounded calculation; equal displayed
endpoints can also conceal a narrower unrounded interval. Treat results near
a rounding boundary as display-precision decisions, not proof of an unrounded
threshold or separation. The rounded bounds do not retain the lost precision.

For an opt-in conservative view, add `--rounding-aware` to the readiness
command. It returns `rounding_aware_readiness` alongside the unchanged default
result; with `--compare` it also returns `rounding_aware_comparison`. The API
functions are `rounding_aware_readiness` and `rounding_aware_comparison`. They
expand each reported endpoint by half of the four-decimal rounding unit, with
outward floating-point rounding. The conservative enclosure may extend slightly
outside the nominal score range.
They assume the final bounds were produced by the CWR scorer's four-decimal
rounding and reject bounds with more than four decimal places. The caller must
establish that provenance; this option cannot authenticate a report or recover
lost precision. A threshold near the enclosure is `UNRESOLVED`; a comparison
whose enclosures overlap or touch is `INCONCLUSIVE`. The comparison retains
all existing compatibility and eligibility checks. Existing results and
policies are unchanged, and other historical limitations, including ladder
interaction, still apply.

For a historical report affected by the ladder limitation above, a separated
bound or threshold result is not a guaranteed conclusion about every possible
resolution of the unassessed verdicts.

For a separate hypothetical binary-resolution range, run
`python -m hbqrs.binary_resolution_envelope <bundle-id> <verdicts-file>`,
optionally adding `--task-contract <file>` and `--weight-profile <file>`.
Inputs use the unique-keys, finite-number parser; without a profile, the
bundle's default weights apply. This opt-in diagnostic uses the
existing scorer on all-NO and all-YES completions of `CANNOT_ASSESS` and
missing selected verdicts, keeping existing `NOT_APPLICABLE` states fixed.
For nonnegative scoring weights these endpoints bound the reported scalar
over all such binary completions, including historical ladder normalization.
They do not cover changing applicability, qualify evidence, establish hard-gate
validity, provide a statistical confidence interval, or predict human judgment.
The completions are hypothetical, not new evaluator verdicts; original scores
and no-resend records are unchanged. This is not candidate promotion.

To inspect saved HBQ-RS reports for one recognizable ladder-risk pattern, run
`python -m hbqrs.decision_readiness_advisory score.json --threshold 50`, optionally
adding `--compare other-score.json`. This recomputes the existing readiness
diagnostic and adds an advisory; it does not alter the reports or rescore them.
A potential match is not proof that a bound was violated, and no match does not
prove that a bound is valid. Missing or unsupported evidence is indeterminate.

Comparison reports `LEFT_ABOVE` or `RIGHT_ABOVE` only for compatible, eligible,
scored reports with strictly separated bounds. Overlapping or touching bounds
are inconclusive. Different visible scoring structures, `scoring_policy`,
`scoring_context`, weights or applicability make reports incomparable. The
historical `strict_interval_comparison_v1` does not compare coverage threshold
policies. These checks do not establish shared judge, prompt or source
conditions. Effective question weights in score reports are rounded to six
decimal places, except that nonzero values rounding to zero are retained. Two
different full-precision weight configurations can therefore have identical
visible weights, especially when weights are very small; even their relative
influence can differ substantially. A compatible result or an empty
`--explain-questions` list does not prove identical underlying weights.
When both reports include the scorer's version 1 weight audit, use
`python -m hbqrs.decision_readiness LEFT --compare RIGHT --require-matching-weight-audit --explain`.
This optional `strict_interval_comparison_weight_audit_v1` policy requires
matching recorded effective domain, component, group, question and penalty
adjustments. It ignores profile names and override order. A missing or
unsupported audit, or different adjustments, makes the pair incomparable.
It works with both the matching coverage and rounding-aware options.
Without the flag, the historical decision is unchanged. The explanation
now lists `weight_profile` for differing effective adjustments or when
only one audit is usable.

For example, penalty question weights 0.0000006 and 0.0000014 both display
as 0.000001. The audit can distinguish those overrides. It cannot verify
the report, recover unmodified registry weights or prove identical inputs.
For comparisons that require that guarantee, independently verify matching
full-precision effective scoring inputs or their trusted frozen binding;
the comparator cannot reconstruct those weights from rounded reports.
For eligible retained binary runs, `compare_verified_binary_runs` uses the
offline verifier and compares frozen registry, bundle and configuration
bindings before it orders scores. This can detect differing scoring inputs
even when displayed question weights match. It verifies local retained
files; it does not authenticate the provider or human review.
Dynamic task contracts additionally require
`--comparison-context-sha256` with a caller-verified shared frozen-context digest;
the tool records that attestation without independently verifying it.

Add `--require-matching-coverage-policy` to opt into
`strict_interval_comparison_matching_coverage_v1`, also available through
`interval_comparison(..., require_matching_coverage_policy=True)`. It reports
the two coverage-policy IDs and marks differing or unavailable policies
incomparable before deciding from status or bounds. An absent `coverage_decision`
is interpreted as the historical scorer convention, `historical_float_v1`;
the current explicit supported object names `decimal_coverage_v1`. A present
value that is not an object, or has a missing or unsupported policy ID, is
unavailable rather than assumed historical. Only that ID is checked; the rest
of the decision object is not validated. This interprets report metadata; it
does not authenticate a report's producer or recheck its arithmetic. Exact
coverage fractions can legitimately differ
between artifacts and are not required to match. With `--rounding-aware`, the
same check also governs the separately named rounding-aware comparison.
The default comparator and its historical outputs remain unchanged.

To inspect which report-visible fields differ, add `--explain` alongside
`--compare`. The optional explanation lists both bundle IDs and differing
field names, including `task_contract`, `domains`, `penalties` and `hard_gates`
when applicable. It does not print contract or criterion text, change the
comparison decision, or prove why a field differs. This historical explanation
does not list coverage threshold policies; the opt-in matching comparison
reports those separately. Matching visible fields do not establish matching
prompts, judge, source, or provenance.

To see which report-visible questions differ, use `--explain-questions` with
`--compare`. It lists question IDs by domain, penalty or hard-gate role when
membership, module, weight or applicability differs. A move between groups
appears as a removal and an addition; duplicate identities in one group cannot
be explained. It does not assess whether a difference is correct, compare
question text or evidence, or change the strict comparison result. Like other
report diagnostics, its output can expose question IDs from private work.

Use `--explain-support` with `--compare` to list matching applicable domain
and penalty questions assessed on only one side. YES and NO both count as
assessed; CANNOT_ASSESS is unassessed. It also counts matched jointly assessed
and jointly unassessed questions and excluded unmatched or inapplicable keys.
Moves and module mismatches are excluded; use `--explain-questions` for visible
structural differences. This describes report-visible support, not exact weight
denominators, evidence, cause or provenance. It does not change comparison
eligibility or invalidate separated bounds, though observed point scores may
use different assessed questions. Question IDs can be sensitive.

These bounds measure sensitivity to unassessed rubric verdicts. They are not
statistical confidence intervals, human-agreement evidence or permission to
promote a rubric candidate.

For worked public examples, see the [established-rubric repeatability study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/the-part-that-arrives-first-repeatability/established-v4), its [authorized source story](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/the-part-that-arrives-first-repeatability/source.md), and the sanitized [Gray Blood long-form comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/gray-blood-ch1-6).

The [QPC24 V9 full-book rebaseline aggregate](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b4ba4c5d2963040ffc6f26010de089e21331a0b4/evaluation-results/hbq-gray-blood-full-book-qpc24-rebaseline-v9-public-result-v1) is work in progress: it reports all selected units without sampling, keeps bounds non-statistical, and makes no rubric promotion.

The [stopped Sol/TTCW development comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-sol-ttcw-stopped-development-20261020/README.md) reports actual method coverage and existing expert-reference agreement. Its unequal, incomplete subsets cannot select a winning method. The [retained LAMP applicability diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-lamp-applicability-development-20261020/README.md) separates complete response membership from binary assessment, inapplicability and unassessability; persistent NA alone does not establish a rubric defect.

The [retained LAMP ordinal development comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-lamp-stopped-development-20261020/README.md) uses human preferences within passage triplets. It reports the lack of shared HBQ/comparator pairs and distinguishes order consistency from agreement with humans.

### Inspect completion-aware decision readiness

Use the optional Python API when a decision needs to consider every supported
resolution of a small number of unassessed or omitted verdicts. Supply the
original module objects, bundle and verdict records; saved score reports or
caller-supplied numeric intervals cannot establish this calculation.
Under the strict import policies, any supplied task contract must also satisfy
the shipped task-contract schema; malformed contracts raise an error before a
readiness decision is returned.

For direct score imports, `strict_import_v3` additionally validates any supplied
task contract against the shipped schema before compiling it, and records the
schema hash in the admission receipt. `strict_import_v1` and `strict_import_v2`
retain their historical verdict-admission behavior for reproducibility. This
checks structure, not whether evidence or quotations are grounded in the source.

For pre-judging and offline response validation, the opt-in `exact_selector_unique_definitions_v3` selector policy enforces the same question-definition uniqueness before compilation, as well as the v2 explicit-selector coverage checks. The offline response-bank API emits a separately identified `supplied_complete_response_bank_v4` receipt and binds the selector policy in its input digest. Existing selector policies and resume semantics remain unchanged. This checks supplied definitions, not their authenticity or literary correctness.

For new direct score imports, `strict_import_v6` additionally rejects duplicate question IDs across all supplied rubric modules before compilation. This prevents distinct hard gates or supplemental questions with the same ID from being silently collapsed by the historical compiler. Repeated selection of the same question from one unique module definition remains permitted; normal duplicate-scored-question rules still apply. The check does not authenticate definitions or assess whether a question is appropriate. Earlier policies retain their original behavior.

`strict_import_v5` validates every supplied rubric module and the bundle against their shipped schemas before compilation. It rejects, for example, a Boolean or string where a numeric component weight is required. Its receipt binds both schema hashes. It retains v4 artifact, task, verdict and duplicate-ID checks; it does not ground evidence or authenticate inputs. Use it through the score API/CLI and the supported ladder and completion helpers. Existing policies and receipts are unchanged.

For historical imports requiring its original definition behavior, use `strict_import_v4`. It retains v3's task
contract, verdict and artifact-identity checks and rejects any duplicate criterion
ID in the full compiled selection before building the admission lookup. This
includes the same criterion selected in both a domain and a penalty role; a
single supplied verdict cannot silently cover both compiled slots. The v4 receipt
records its distinct policy and compiled question count. No deduplication,
criterion rewriting or scoring change is performed. The direct Python
`hbqrs.scoring_v2.score_bundle` API, `cwr score --admission-policy strict_import_v4`
(both report versions), and the optional ladder-import API/CLI accept this policy.
Artifact identity inferred from a valid task contract propagates to both ladder
reports. Structured-file parsing remains a separate opt-in policy.

Existing defaults, `historical_permissive_v1` and `strict_import_v1`–`v3` retain
their prior behavior and receipt shapes, including historical duplicate-compiled
selection handling. This policy does not relabel old imports or frozen runs.
Finite/grouped completion and completion-readiness helpers also accept an explicit
v4 selection, retaining the v4 admission receipt and duplicate-ID rejection.
Their existing v1–v3 behavior remains unchanged. The supplied
response-bank API still names v3 internally under its existing versioned receipt
contract. V4 is not automatically substituted there. Duplicate-ID rejection is
structural admission, not quotation grounding, native authenticity or semantic
validation of the judgments.

Task contracts may opt into `contract_version: 2` for corrected instructions
on absence requirements: YES means the prohibited condition is absent, NO means
it is present, and insufficient evidence remains CANNOT_ASSESS. Version 1
retains its historical compiled guidance so saved prompts can be verified and
replayed. The version-specific schema hash is recorded by `strict_import_v3`;
automatic long-form route generation continues to use version 1. A versioned
instruction does not by itself verify a judgment or change old results.
Low-level historical compilation preserves legacy behavior for other version
values; schema-validated entrypoints, including `strict_import_v3`, reject
invalid or missing versions.

The default score CLI retains `historical_permissive_v1` for replay. It does
not validate the structure of imported verdict evidence: for example, a
nonempty string can be carried into a report in place of an evidence array.
The CLI warns on non-array evidence in this mode but keeps historical scoring
and report output unchanged. The warning is not a complete input validation.
Use strict admission for new imports; it checks declared evidence structure,
not whether the evidence is actually grounded in the source.

For new imports, opt in with `cwr score --admission-policy strict_import_v7`,
`scoring_v2.score_bundle(..., admission_policy="strict_import_v7")`, or
`validate_response_bank(..., admission_policy="strict_import_v7")`. The optional
`python -m hbqrs.ladder_uncertainty` CLI also accepts this admission policy. This adds
one check to v6 import admission: a selected task-contract v2 binding requirement
using `verification.method: absence` applies throughout its evaluated scope, so
a `NOT_APPLICABLE` verdict is rejected even with a nonblank note. Use YES when
the prohibited condition is absent, NO when present, and CANNOT_ASSESS when
there is insufficient evidence. The policy does not decide which of those
verdicts is correct.

The response API opts into a separately identified
`supplied_complete_response_bank_v6` receipt that binds both selector and import
policies. The scoring CLI default, previous policies and receipts, v1 task
contracts, and conditional gates remain unchanged. New binary and long-form
judge runs can opt in; see [Judging](judging.md) for resume and verification.

Direct scoring can check bundle selectors independently of verdict admission.
Use `cwr score BUNDLE verdicts.json --selector-policy exact_selector_unique_definitions_v4`
or `scoring_v2.score_bundle(..., selector_policy="exact_selector_unique_definitions_v4")`
to reject unknown question and group IDs before scoring. Use
`exact_selector_coverage_v2` if every explicit question ID must also survive
the component's group filter. Both CLI report versions and the v2 API record
an explicitly selected policy in `selector_policy`. Omitting the option
preserves the existing behavior and report format.

For a saved verdict bank, the command-line entry point uses the same API and
defaults to strict structured input and `strict_import_v5` admission:

```bash
python -m hbqrs.completion_readiness prose.short_story verdicts.json --artifact-id STORY_ID --threshold 40
```

Add `--compare other-verdicts.json --compare-artifact-id OTHER_ID` to compare
two banks instead of specifying a threshold. Both bank files are read from the
same supplied bundle and task contract. Exact source-file hashes and the input
parsing policy are included in the output. `--max-cases` limits enumeration;
exceeding it withholds completion bounds. These results retain the fixed-verdict,
context and evidence limitations below; they do not change historical scores.

Add `--coverage-threshold-policy decimal_coverage_v1` to either completion
command to use exact decimal coverage eligibility for the original bank and
each synthetic completion. The readiness command also supports `grouped` and
`grouped_omitted` with this option under their existing guards. For `--compare`,
both banks use that same
explicit policy; Python's `comparison` accepts `coverage_threshold_policy`
too. The result records a distinct policy and implementation binding; fields
named `historical_report` and `historical_comparison` describe the original
banks under the selected decimal coverage rule in this mode. Score arithmetic
and rounding remain historical. Grouped completion requires every domain to
retain an assessed question, fixed valid gates and the other grouped guards.
Every scorer-only completion then has all applicable positive verdicts assessed,
so exact coverage is one; this is not a claim of human or evidence completeness.
Omitting the option preserves prior behavior.

For banks supported by the guarded grouped API, add
`--completion-method grouped` to use grouped extrema in the same command,
including comparisons. This emits `grouped_completion_decision_readiness_v1`
and the grouped envelope's own work accounting; it does not change the finite
default or silently fall back to a different method. Grouped completion requires
strict v2 or newer admission, fixed valid gates, an assessed question in each
scored domain and no ladder spanning domains; unsupported banks raise an error.
Its own work limits apply, and `--max-cases` is rejected because it controls
only finite enumeration. In Python, supply `completion_method="grouped"` and
an explicit `admission_policy="strict_import_v3"` (or later); the API's legacy
default remains v1. Both methods operate on mechanical substitutions, not new
judgments or statistical confidence intervals. The opt-in `strict_import_v7`
policy validates the original bank, including version 2 absence gates. Completion
continues to consider all three mechanical replacement states, including states
that v7 would reject as imported judgments. Its envelope is therefore a
conservative scorer-only superset, not an enumeration of v7-admissible evidence;
a non-scored synthetic state can still withhold bounds.

For a bank with omitted selected criteria, `--completion-method grouped_omitted`
uses the same grouped guards and treats each omission as `CANNOT_ASSESS`
inside the scorer only. It records a separate policy and the original input
binding; the synthetic placeholders are not admitted judgments or evidence.
The ordinary `grouped` and default finite methods retain their prior behavior.
Omitted hard gates or any other unsupported grouped condition still prevent a
result; this method does not establish provider authenticity or validity.

Given `modules`, `bundle` and an original bank `left_verdicts` whose artifact ID
is `left`, inspect an inclusive threshold (`score >= 40`):

```python
from hbqrs.completion_readiness import readiness

threshold_result = readiness(
    modules, bundle, left_verdicts,
    artifact_id="left", threshold=40, max_cases=243,
)
print(threshold_result["completion_readiness"]["relation"])
print(threshold_result["completion_readiness"]["bounds"])
```

The API recomputes the existing finite completion envelope using `NO`, `YES`
and `NOT_APPLICABLE` replacements, holding other verdicts and the task contract
fixed. `ROBUSTLY_MEETS` requires its lower endpoint to meet the threshold;
`ROBUSTLY_BELOW` requires its upper endpoint to fall below it. Otherwise the
relation is `UNRESOLVED`. For an invented four-question ladder fixture, the
historical upper bound is 35, while completion bounds are 25–45: the historical
threshold-40 result is `ROBUSTLY_BELOW`, but the completion result is
`UNRESOLVED`. This illustrates a mechanical failure mode, not its prevalence.

With another original bank `right_verdicts` whose artifact ID is `right`, compare
under the same supplied modules and bundle:

```python
from hbqrs.completion_readiness import comparison

pair_result = comparison(
    modules, bundle, left_verdicts, right_verdicts,
    left_artifact_id="left", right_artifact_id="right", max_cases=243,
)
print(pair_result["completion_comparison"]["relation"])
```

`LEFT_ABOVE` or `RIGHT_ABOVE` requires strict separation of the two completion
ranges. Overlapping or touching endpoints are `INCONCLUSIVE`. The two banks'
completions are considered independently; this does not model shared latent
evidence or establish a preference between authors or models.

The default maximum is 19,683 combinations **per bank**; `max_cases` may lower
that cap, so a pair may require up to twice the selected budget. This is a work
bound, not a time guarantee. `UNAVAILABLE` withholds decision bounds when a cap
is exceeded, any completion is not `SCORED`, or the historical report is not
`SCORED` or has invalid/unresolved hard gates. Unsupported inputs raise an
error. Strict import admission checks structure and declared evidence; it does
not ground references against source text or admit synthetic replacements as
new judgments.

Completion extrema are computed from the scorer's four-decimal displayed scores.
Thus a `ROBUSTLY_MEETS`, `ROBUSTLY_BELOW`, or strict separation relation is a
display-precision decision and can differ from one based on unrounded scores
near a rounding boundary. Add `--rounding-aware` to this command, or pass
`rounding_aware=True` to `readiness` or `comparison`, to retain the original
output and add a conservative enclosure and relation. It expands each completion
endpoint by half a four-decimal unit plus outward floating-point rounding;
overlap becomes unresolved or inconclusive. This assumes the completion scores
were produced by the pinned CWR scorer and does not recover precision, address
other model or scorer uncertainty, or improve an unavailable completion result.
The finite, grouped and grouped-omitted methods keep their existing guards and
limits. The original default and its historical meaning are unchanged.

The output retains `historical_report`, `historical_readiness` and, for pairs,
`historical_comparison` separately with their existing meanings. Pair comparison
keeps the existing report-visible compatibility checks, including scoring
context, weights and applicability. Those checks and shared arguments do not
authenticate judge, prompt or source conditions. The legacy comparison's frozen
context digest is a caller attestation; this API accepts no such digest and
leaves dynamic-task comparisons incomparable when that attestation is required.

These finite, fixed-verdict scorer bounds are not statistical confidence
intervals, calibrated model uncertainty, human-alignment evidence, promotion
criteria or authority for unattended acceptance. Historical scoring and runtime
defaults remain unchanged.

## Review exact placeholder notes

The optional `diagnose_placeholder_notes` helper flags a small set of exact
placeholder or pending notes in normalized verdicts, including CANNOT_ASSESS
and other states. Given a response-bank validation `result` as shown in the
next section, it does not reject, modify, score, or reclassify a response:

```python
from hbqrs.response_validation import diagnose_placeholder_notes

diagnostic = diagnose_placeholder_notes(result["normalized_verdicts"])
print(diagnostic["finding_count"], diagnostic["findings"])
```

The findings contain the zero-based input index, question ID and verdict, not
the note or source text. Matching ignores case, surrounding whitespace and
trailing periods, and covers only `placeholder`, `pending`, and `placeholder
while criteria are loaded`. A longer literary comment using “placeholder” is
not flagged. A finding warrants review but does not prove a verdict wrong;
absence of a finding does not establish quality or completeness. This separate
diagnostic does not change existing validation receipts, historical results,
runtime admission or retry behavior.

## Validate a supplied complete response bank offline

`hbqrs.response_validation.validate_response_bank` checks raw JSON responses
against supplied modules, a bundle, artifact/context text and an optional task
contract. It calls no judge and returns no score.

```python
from hbqrs.response_validation import validate_response_bank

# Each entry binds one requested batch to its unmodified raw response text.
# requested_batches must partition the entire compiled bank in runner role order.
result = validate_response_bank(
    modules, bundle, requested_batches,
    artifact_id="example", artifact_text=artifact_text,
    context_texts=context_texts, task_contract=task_contract,
)
print(result["membership_complete"], result["verdict_counts"])
```

Each batch has exactly `question_ids` (a nonempty list of strings) and
`response_text` (raw JSON text). Request IDs must cover every compiled question
once, ordered by hard gates, domains, penalties, then supplements; preserve
compiled order within each role. Verdicts inside a response may arrive in any
order and are returned in request order. Use raw text rather than parsed objects
so duplicate JSON keys remain detectable.

New runs, CLI validation, compilation, bundle export and judge-prompt rendering,
and this API reject unknown question
or group selector IDs and duplicate question definitions by default
(`exact_selector_unique_definitions_v4`). This default preserves normal
intersection semantics; unlike v3, it does not require every explicit ID to
survive a group filter. The lower-level
historical core remains permissive. Existing runs retain their recorded policy;
older runs without a policy resume with `historical_permissive_v1`. Explicit
historical mode preserves that behavior and must not be described as strict
selector validation. Native runs pinned to older runtime bytes require their
original runtime; this policy does not migrate those receipts.
Within a component, nonempty `include_question_ids` and `include_group_ids`
are intersected: a question must satisfy both filters. The default policy
checks each name and global question-ID uniqueness; it does not promise
that every listed question survives the group filter. Offline `membership_complete`
also refers to the compiled bank, not to every question named before filtering.

For custom bundles that require every explicitly named question to be included,
opt in to `exact_selector_coverage_v2`. It rejects a question excluded by that
component's group filter before judging or offline response parsing. It keeps
group-only expansion, empty filters and intersection semantics unchanged. New
runs may select it through `--selector-policy` and the offline API through
`selector_policy`; the new-run default is `exact_selector_unique_definitions_v4`.
The opt-in coverage policy
records a distinct `supplied_complete_response_bank_v3` receipt and input digest.
Existing runs retain their original policy and cannot be upgraded on resume.
It checks declared selector coverage, not native provenance, correctness or
whether the chosen questions are sufficient for the intended evaluation.

For the frozen execution contract required by independent run verification,
copy the recorded policy as described in [Judging](judging.md).

Offline validation defaults to a `supplied_complete_response_bank_v5` receipt
whose input digest includes the selector policy. Pass `exact_selector_ids_v1`
explicitly to reproduce the prior v2 receipt and digest. To reproduce a
prior v1 receipt
and digest, pass `selector_policy="historical_permissive_v1"` explicitly. That
option also retains historical permissive selector handling.

The API requires the existing canonical module, bundle and versioned task
schemas. It uses finite JSON parsing, the exact batch response schema, the
runner's evidence normalization without repairs, and `strict_import_v3`.
Exact quotes must occur contiguously in the supplied artifact or ordinary
context. References and summaries remain declarations: acceptance does not
verify their truth, location or sufficiency. Canonical `CANNOT_ASSESS` and
`NOT_APPLICABLE` values remain visible; complete membership does not imply all
questions received a binary assessment. NA requires its strict-import activation
reason; the current wire contract permits a blank CA note.

Malformed supplied data raises `ResponseBankValidationError`, with
`failure_type` and optional one-based `batch_number`, without echoing supplied
prose. Runtime/environment errors can still propagate. Successful results have
status `SEMANTICS_VALIDATED_ONLY`, normalized verdicts, counts and digests of the
supplied values, raw responses and derived schemas. These digests do not prove
what a judge received or authenticate provider/native execution, source identity,
applicability or quality. The API supplies no judge/run identity, repairs or
promotion decision. Scoring behavior is unchanged.

## Bias controls

For a retrospective or prospectively specified comparison with missing scalar
scores, `hbqrs.pairwise_bounds.pairwise_agreement_bounds` accepts one row per
planned item with `id`, `group`, `reference`, and `score`. Use `None` for an
unavailable reference or score and `within_groups=True` for within-group pairs.
The caller must establish provenance, eligibility and consistent score direction.
The function excludes missing or tied references from its denominator, assigns
half credit to observed score ties and allows each unresolved score pair 0–1
credit. It reports counts and relaxed outer bounds; because pairs share items,
those extrema need not be jointly attainable. Float endpoints are rounded
outward when needed to contain their exact rational values; a mathematically
zero-width bound may span adjacent floating-point values. The exact numerators
are recoverable from the reported counts. The default policy is
`reference_conditioned_pairwise_outer_bounds_v2`; pass the explicit policy
`reference_conditioned_pairwise_outer_bounds_v1` to reproduce historical
nearest-float endpoints, which can be slightly inward. Neither policy changes
the pair counts or the underlying exact rational bounds. An empty eligible denominator
returns null bounds. These bounds are conditional on available references; they
are not full-population bounds, confidence intervals, human validation or a
substitute for reporting missingness and the study's prespecified analysis.

Hide author and model identity. Shuffle candidate order. Do not reward length or rhetorical confidence unless a leaf asks for it. Keep user-taste overlays out of the craft total.

## What this is not

HBQ-RS does not claim human-agreement proof from syntax checks or a single uncalibrated model. Calibrate against a labeled set before treating deltas as significant.


### Named ChatGPT CLI receipts for new runs

`codex_native_rollout_named_chatgpt_v4` is an explicit opt-in native receipt
policy. It retains unique-key/finite JSON and classified non-tool item admission,
but requires the distinct `cwr_no_retry` provider identity in session metadata
and rejects conflicting turn/applied provider settings. Original rollout and
CLI event bytes are retained and hashed; the alias is never projected as `openai`.

Only this policy adds process-local CLI configuration selecting `cwr_no_retry`,
forcing ChatGPT login, requiring OpenAI authentication, disabling WebSockets and
setting HTTP and stream retry budgets to zero. It sets no endpoint URL or API
key. Existing tool-disable flags and the environment allowlist still apply.
The installed CLI rejects retry overrides for its reserved built-in `openai`
provider; the separate name expresses these settings without persistent config
changes. Native config acceptance is not authenticated transport acceptance.

The binding records the exact launch policy, reader/dependency hashes, runner
hash and declared home. Use one attempt, `terminal_sidecar_v1` and
`batch_question_ids_v1`, as for the preceding native receipt policies. A failed
or ambiguous attempt remains retained and cannot be automatically resent.
These controls and receipts do not attest current Desktop-account equality,
backend identity, complete enabled tool inventory, or one physical transmission:
auth recovery and other transport behavior can be separate from retry budgets.

V1–V3 implementations and meanings are preserved. Do not relabel old receipts,
upgrade policies on resume or use the alias with those older policies. Frozen
runs require their original source-pinned runner; new runner bytes do not migrate
them. V4 applies only to newly configured runs.


### Catalog tools-off receipts for new Sol/high runs

`codex_native_rollout_catalog_tools_off_v5` adds the qualified
`sol_no_tools_20261130` model catalog (SHA-256
`d376ce60d4b652bc716126ff4e260205474c63b81dc4822bda4dacb2186c8df6`)
to the V4 process-local launch settings. Pass its absolute source file as
`run_judge(codex_model_catalog_path=...)`. V5 requires `gpt-6.1-sol`/`high`.
The source path and exact bytes/hash/profile are bound into run configuration;
a create-only `codex-model-catalog.json` copy is initialized after response-schema
initialization and used by the CLI. Missing or changed retained copies stop resume;
source/path changes cannot silently rebind the run. Checkpoint replay also checks
the retained catalog, and it is reread immediately before each native launch.
A partial initialization is retained for reconciliation, never overwritten.

The launch additionally disables `sleep_tool` and `current_time_reminder`, disables
experimental request-user-input, and disables multi-agent v2 native tools. The
existing read-only sandbox and tools-off settings remain. These settings address
the native extra tool surfaces observed in the failed V4 run; that run remains
held and cannot be resent or upgraded.

V5 parses original rollout bytes and accepts at most one response-item
`configuration_update` with exactly `type` plus `reasoning: {effort: <requested>}`.
Unknown fields, changed effort, repeated updates, `additional_tools` fields and
tool activity are rejected. No records are stripped or projected into a historical
policy. V1–V4 source/receipt meanings remain unchanged; source-pinned old runs need
their original runner. The catalog/configuration and observed activity remain
operational evidence, not provider authentication, complete backend inventory or
an absolute single-transmission guarantee.


### Goals-disabled catalog receipts for new runs

`codex_native_rollout_catalog_goals_off_v6` retains the V5 catalog, record admission
and one-attempt requirements and adds `--disable goals` to the process-local
launch. V6 binds `goals: false`, its exact reader and the unchanged V5 binding.
Its receipt nests the original-byte V5 projection under its actual V5 identity;
it does not relabel a V5 receipt or modify V5 globals. The additional flag addresses
the goal tools observed with the preceding profile in full native execution.

Use the same explicit `codex_model_catalog_path` and qualified Sol/high catalog.
V6 preserves V5's frozen-copy, source/path drift, pre-launch check and rejected
raw-record retention rules. Switching an existing V5 run to V6 fails configuration
equality before dispatch; only fresh runs may select V6. V1–V5 remain historical
contracts requiring their original source-pinned runner. A zero-tool native
rendering check is operational evidence for the reviewed runtime, not proof of
backend identity, complete future tool inventory or physical-send cardinality.


### Explicit global-instruction-augmented receipts for new runs

`codex_native_rollout_agents_augmented_v7` is a separately configured augmented
condition for fresh Sol/high grading. It keeps the V6 catalog, goals-off, tools-off
and retry controls. Its V5-derived original-byte projector requires exactly one
additional user message typed as `agents_md.instructions` plus
`environments.environment_context`, with exactly two input-text parts and the
bound turn. The first part must be exactly 19,852 UTF-8 bytes with SHA-256
`1b5e814b09357ccd0bbc472fac0c6dec96755e8778b6bca45c955117489c3ee4`.
The environment remains variable; receipts record its actual byte count/hash and
the original message-line hash. Exactly one separate `user.text` prompt must still
equal the frozen grading prompt. Missing, changed or repeated instructions fail.

Before dispatch V7 reads the selected `CODEX_HOME/AGENTS.md`, checks exact source
SHA-256 `628d4c5c2ef7d31d546c847753b0865ce797351e0eb91f1f459220acb4c58c13`,
and checks the observed no-directory native wrapper around its UTF-8 trimmed body.
The wrapper is `# AGENTS.md instructions`, two newlines, `<INSTRUCTIONS>`, newline,
the body, newline, `</INSTRUCTIONS>`. Source path/hash/size and wrapped hash/size
are bound into run configuration and rechecked immediately before launch;
post-run admission checks the actual first part. Source construction matches the
reviewed native UserInstructions format and saved run readback, not an attestation
of the installed executable's source. Environment contents are hashed as observed,
not presumed constant or instruction-free.

This is an AGENTS-and-environment-augmented condition and must never be described
as pristine or pooled silently with a condition lacking those instructions.
Original bytes, strict JSON/item/tool checks, capture/replay and no-resend rules
remain. V1–V6 sources and receipts remain unchanged: V7 cannot upgrade, repair,
reclassify or resend any old V6 attempt. Use fresh inputs/attempt identities under
the approved study; existing source-pinned runs require their original runner.

`codex_native_rollout_agents_observed_v8` is a separate policy for new runs.
It records the selected global instruction file and native wrapper at the start
of a run, rather than requiring V7's historical hash. It verifies the recorded
source before dispatch and checks the native rollout against that source during
capture. Receipts retain the observed instruction and environment hashes; replay
uses the retained rollout, so a later instruction update does not rewrite the
earlier condition. This is still an augmented condition: report changes in
instructions when comparing runs. V8 does not change old receipts or authorize
retrying a previous attempt. Source binding does not attest the provider's
backend model or prove the full tool inventory.


### Exact decimal coverage decisions (opt in)

New `score` and single-artifact `judge` runs can select
`--coverage-threshold-policy decimal_coverage_v1`. The Python entry points are
`scoring_v2.score_bundle(..., coverage_threshold_policy="decimal_coverage_v1")`
and `runner.run_judge` / `runner_v2.run_judge` with the same keyword. The default
`historical_float_v1` preserves the existing scorer and report bytes. The core
scorer itself is unchanged.

This policy fixes a boundary such as 33.3 assessed domain points out of 100 at a
0.333 minimum: historical floating arithmetic can place coverage just below the
minimum even while the report displays 0.333. The opt-in decision computes exact
rational products and sums from the shortest decimal spellings of each finite
float-converted scoring operand: domain points, leaf weight, each ancestor-group
weight, component weight and minimum coverage. It uses the compiler's selected
leaves and the scorer's effective states, including ladder enforcement. It does
not use rounded report weights, a tolerance, or the four-place coverage display.
Already-materialized weight-profile operands retain their materialized values;
this does not recover the original lexical precision of JSON/YAML numbers or
change profile materialization.

Within each active domain, assessed weight is YES plus NO and applicable weight
also includes CANNOT_ASSESS; NOT_APPLICABLE is excluded. Domain fractions are
weighted by active domain points. The exact fraction is compared inclusively to
the exact minimum. A `coverage_decision` object records both fractions, the
policy, the comparison and the historical status. Only the threshold-dependent
status changes: score values, displayed coverage, confidence, hard-gate priority
and the absent-observed-score rule retain their existing behavior. An interval
or displayed coverage alone is not evidence that the threshold was met.

The runner binds this policy and its implementation-file hash in `run.json`,
uses it in `score.json`, and retains it in the deterministic `score.v2.json`
descendant. Resume with an omitted choice preserves the recorded choice; any
explicit change or implementation drift is rejected. Missing historical fields
mean historical arithmetic and remain absent. Existing runs cannot opt in on
resume, and historical source-pinned runs still require their original runner.
Use a separately configured new run or a separately named offline descendant
when a new decision policy is needed; do not overwrite frozen historical results.
A scoring-policy change alone never authorizes repeating an occupied or ambiguous
provider request; reuse retained verdicts for an explicitly named offline descendant.
This option currently covers direct scoring and single-artifact judging, not
long-form hierarchy, response-bank admission or completion-envelope policies.
It makes no change to judgments, evidence grounding or provider receipts.

For a completed binary run using `decimal_coverage_v1`, independent
`verify_binary_run` replay requires the independently frozen execution object
to include `coverage_threshold` equal to the original policy/implementation
SHA-256 binding. The current implementation must match that pin, and the run
configuration and both score reports must replay exactly. If this field is
absent, verification retains historical float coverage and expects no such run
binding. A binding copied only from a mutable run manifest does not establish
original provenance. Finite completion analysis and the verified pair completion
workflow also accept an explicit Python keyword
`coverage_threshold_policy="decimal_coverage_v1"`. The verified pair path
requires the same independently frozen coverage binding on both runs before it
computes envelopes; early incompatible or ineligible results compute none.
The exact policy is applied to the original bank and each synthetic completion
when deciding score eligibility. A non-scored completion withholds the numeric
bounds. Score arithmetic and rounding remain historical, and grouped completion
methods do not support this opt-in. Defaults and historical receipts remain
unchanged. Verification establishes local consistency, not provider
authentication or human validation.

## Opt-in pairwise order dispositions

`hbqrs.pairwise_order_v1.reconcile_pairwise_orders(forward, reverse)` preserves
the displayed choices from A/B and B/A presentations and maps them to the
original A/B frame. A/B means `ORIGINAL_A`; B/A means `ORIGINAL_B`; two ties
mean `TIE`. One or two `CANNOT_ASSESS` responses give `CA_MIXED` or `CA_BOTH`;
other complete disagreements give `ORDER_DISCORDANT`. An unavailable order
uses `None` and yields `MISSING_ONE` or `MISSING_BOTH`. Raw order choices are
retained, so an abstention paired with a missing result is not lost.

For two readings of each order, use displayed positions throughout:

```python
from hbqrs.pairwise_order_v1 import reconcile_repeated_orders

result = reconcile_repeated_orders("A", "A", forward_repeat="A", reverse_repeat="A")
# fixed_order: both presentations repeat their previous choice.
# swapped_order: ["both_first", "both_first"]; status: MIXED.
```

Only four choices of the same underlying text give `ORIGINAL_A` or
`ORIGINAL_B`; four ties give `TIE`. A missing or unassessable slot yields
`INCOMPLETE`, otherwise inconsistent choices give `MIXED`. The two
`passes` retain the single-reading reports. `fixed_order` compares the
two forward and two reverse judgments separately; `swapped_order`
compares the two positions within each reading. A strict reversal on
swap is labeled `both_first` or `both_second`. Repeated ties are
`tied_twice`, not stable strict preferences. A missing comparison also
covers an abstention, which remains visible in the original pass.

This opt-in policy does not validate native provenance or establish accuracy.

### Did the preferred revision improve the draft?

Use `reconcile_revision_orders` when each reading also assessed both edits
against the unedited draft. For example, a forced choice can consistently
favor an edit that merely preserves the draft over one that damages it:

```python
from hbqrs.pairwise_order_v1 import reconcile_revision_orders

level = dict(grounded=True, change="level", voice="kept", defect="no")
worse = dict(grounded=True, change="worse", voice="kept", defect="yes")
ab = dict(choice="A", A=level, B=worse)
ba = dict(choice="B", A=worse, B=level)
# Illustration of identical recorded outcomes; use fresh readings for repeats.
result = reconcile_revision_orders(ab, ba, forward_repeat=ab, reverse_repeat=ba)
assert result["preference"]["status"] == "ORIGINAL_A"
assert result["consistent_improvements"] == []
```

Supply the displayed positions in each reading. The output names edits
by the first presentation: `ORIGINAL_A` is the first edit, not the unedited
draft. Choices follow the pairwise rule above. Set a missing reading to
`None`; an ungrounded assessment makes that comparison incomplete.
For each edit, `against_draft` counts observed change (better/level/worse),
voice (kept/lost), and new defect (yes/no); each can also be unclear.
Only four grounded readings of better, kept and no new defect qualify.
Both edits can qualify even if preferences split. An empty list means
neither met that standard, not necessarily that both were worse.
It does not change historical analyses that used other reconciliation rules;
select it explicitly in new studies and keep their results separate.

### Which checks improved twice, and which still fail?

For two independently graded versions with a repeat of each, compare
the same checks by ID. A tied total can hide both a repair and a new
failure. Here the date improved, the speaker attribution regressed and
the setting still failed:

```python
from hbqrs.revision_verdicts import compare_revision_verdicts

before = dict(date="NO", speaker="YES", setting="NO")
after = dict(date="YES", speaker="NO", setting="NO")
# Illustrative identical repeats. In use, supply fresh judgments.
report = compare_revision_verdicts(
    before, after, original_repeat=before, revision_repeat=after)
assert report["repaired"] == ["date"]
assert report["new_failure"] == ["speaker"]
assert report["still_fails"] == ["setting"]
```

Use a common nonempty roster of nonblank IDs. Include absent readings
as explicit `None`. The lists partition the planned checks:

- Any missing verdict puts the check in `missing`. Otherwise a
  NOT_APPLICABLE or CANNOT_ASSESS puts it in `unassessed`.
- Any remaining disagreement between readings of the same version
  goes in `disputed`, even if both before/after differences are zero.
- Repeated NO → YES and YES → NO changes give the two directions above.
  Repeated NO → NO and YES → YES yield `still_fails` and `still_passes`.

These are verdicts, not proof of a cause or a score change. Check the
source spans: the same question may fail for two different reasons.
Verify that IDs still address corresponding material after a rewrite;
matching line numbers alone is not sufficient. See the
[script and nonfiction comparison](../evaluation-results/hbq-script-nonfiction-v1/README.md#which-checks-changed-twice).

### Did the assessment change on repeat or when the edits moved?

Pass `explain_changes=True` to the revision helper above. For example,
inspect `result["assessment_changes"]["ORIGINAL_B"]["change"]` for
the second edit's comparisons with the unedited draft. Each of
`change`, `voice` and `defect` reports two lists:

- `fixed_order`: first reading to repeat, for the forward display
  and then the reverse display.
- `swapped_order`: first position to second position, for the first
  reading and then the repeat. For ORIGINAL_B this means reading the
  reverse display first, so both edits use the same direction.

For example, `better_to_worse` means the same edit went from helping
to hurting the draft. An unchanged definite answer gives `same`.
Missing or ungrounded evidence gives `unavailable` for that edit;
otherwise an unclear answer gives `unclear`, even with two unclear
answers. A grounded assessment of the other edit remains inspectable.
The option does not change the preference or improvement rules.
The same four readings supply both lists, so a single unusual judgment
can change both. These counts do not isolate a causal position effect.

## Summarize evidence repairs

`python -m hbqrs.evidence_repair_summary RUN_DIR` reports the number of saved
non-verbatim quotation claims converted to summaries, grouped by question.
It follows consecutive saved batch checkpoint hashes and identifies batches
without an audit as unknown. Supply `--expected-head SHA256` to compare the
last inspected checkpoint with a separately retained hash.

This is a read-only summary of checkpoint declarations, not full run or
provider verification. It does not establish that a summary supports the
verdict or that a repaired quote makes the verdict wrong. A partial run may
have further batches, and no historical score or evidence is changed.

In completed `cwr longform` output, `status` still describes the whole-work
hard gate. Use `scorer_status` to see whether scoring is complete or provisional;
a valid hard gate can accompany a provisional score. The `score_assessments` list shows both states,
weighted coverage, minimum coverage, and the saved final score for each
evaluated scope. A null observation can still have lower and upper bounds.

For an existing run, use `cwr workflow-readiness OUTPUT_DIR` to read the
same fields from its saved score files without resuming or grading again.
Missing score files are reported as unavailable. Both report rendering
and saved-score readiness reject an explicit scorer status that conflicts
with its control gate, or a `SCORED` label without an observation. Bounds
alone can accompany a provisional score. Historical reports without the
optional label remain readable; rounded coverage does not determine status.

Long-form segmentation version 6 retains version 5's handling of compact numbered contents lists, wrapped repeated title lines and repeated standalone prologue, epilogue, interlude or afterword entries. With an explicit contents label, it also recognizes entries where an unpunctuated title follows a chapter number, provided at least three distinct list identities match later standalone headings. This handles, for example, hyphenated written numbers in the Project Gutenberg edition of *Little Women*. Source text stays in front matter, which may still be eligible for local evaluation. Detection remains heuristic: inspect all units and scope, including nested headings and front matter, before judging. Recorded versions 2 through 5 remain available for workflow resume and proof reconstruction; new workflows record version 6.

Long-form segmentation version 3 recognizes numbered chapter, part and book headings (digits, Roman numerals, single letters and common number words) rather than arbitrary words following those prefixes. This avoids treating prose such as `book then. ...` as a heading, but custom named headings without a recognized number may require explicit editing or another structure. Prior version 2 workflows keep their recorded segmentation during resume and proof verification; their saved artifacts are not rewritten. Version 3 remains available for earlier workflows. Segmentation remains a heuristic: inspect its units before judging.

Long-form segmentation version 7 is an explicit `longform --segmentation-version 7` option for chapter-level analysis. It applies version 6 contents handling, then, when numbered chapter headings exist, retains chapter and standalone prologue/epilogue/interlude/afterword boundaries but does not split on numbered book or part labels. All source text remains present; a label between chapters is included in the preceding unit. When no numbered chapters are recognized, version 7 uses the version 6 boundaries. Check the resulting units: this is a lexical scope choice, not reliable discovery of a work's hierarchy, and it can merge legitimate parts or subchapters. Version 6 remains the default; existing workflows resume with their recorded version and an explicit incompatible version is rejected.

Long-form segmentation version 8 is an explicit option for editions that place a Roman chapter number on its own line, followed immediately by a short title and a blank line. When no explicit numbered chapter headings are found, it recognizes this format only if its first three candidates are I, II and III; it preserves later labels as printed, including numbering errors, and uses chapter-only boundaries as in version 7. It does not validate chapter order or infer a document hierarchy. Standalone numbered sections can be mistaken for chapters, and other formats can be missed, so inspect the result before judging. Existing versions and the default remain unchanged.

Long-form segmentation version 9 is an explicit option that extends version 8 by moving a bare, numbered part, book or phase heading, with an optional adjacent blank-separated quoted underscore-formatted epigraph and optional nonempty -- attribution, into the following first chapter. It requires the next recognized chapter to be numbered 1, I, one or first, with no intervening recognized unit and at most 1,200 characters between the end of the parent-heading line and the chapter. Ambiguous multiple parent headings are left unchanged. This source-preserving lexical rule does not prove document hierarchy; inspect the resulting units, especially epigraphs and front matter, before judging. Existing versions and the default remain unchanged.

Use `--segmentation-version 10` when a numbered **Volume** introduces
a new first chapter. It adds Volume to version 9's parent labels under
the same placement and ambiguity rules. In the tested *Emma* edition,
Volume II now starts the new Chapter I instead of ending Chapter XVIII.
Inspect front matter separately. Use the same version with
`init-score-profile` and `longform`; regenerate samples and profiles
for a new segmentation rather than reusing earlier unit IDs.

For a long-form report, **complete local coverage** means every unit except
declared non-substantive front matter was selected. Only the first unit
can be front matter. A sample must leave at least one eligible unit out.
When assembling a report, CWR checks the route and work map against
the supplied segmentation, including the source digest and selected
unit IDs. Standalone assembly also checks that the task contract names
the segmented artifact, agrees with the route's completion status and
refers to known scopes. A chapter unchanged between drafts does not make the earlier
route valid for the new manuscript. If the opening text is supplied,
an excluded unit must satisfy the brief non-prose rule.
When local results are supplied, Markdown, HTML
and the local SVG chart require exactly those selected IDs in source order. Dropping results
from a complete report does not turn it into a sample. A standalone report
with no local results shows local coverage as unavailable. These consistency
checks cannot verify the segmentation against a manuscript that was not
supplied, or guarantee that every criterion received an assessment.

When comparing drafts, select corresponding chapters in advance and check
that the passages still correspond after edits. Report which units were
omitted and show the whole-work score and local mean separately. In a
[six-chapter comparison](../evaluation-results/hbq-chapter-sampling-v1/README.md),
the blend favored the rewrite even though its mean chapter score fell.
Bounds on the sampled scores do not cover the effect of omitting chapters.

### Where do chapter and whole-work verdicts disagree?

To find where the two views disagree, use
`hbqrs.chapter_sensitivity.compare_scope_verdicts(original, revision,
original_chapters=before, revision_chapters=after)`. The first two
arguments map question IDs to whole-work verdict strings; the keyword
arguments map matching chapter IDs to such dictionaries. Use comparable
questions and declare corresponding chapters explicitly. Only questions
with YES or NO everywhere enter the comparison. Missing IDs and shared
but unassessed questions are counted separately. For each changed ID,
`whole` and `chapters` give +1 for NO to YES, −1 for YES to NO and 0
for no change. An empty change list with zero fully assessed questions
means no comparison was possible. This diagnostic neither verifies the
manuscripts nor substitutes counts for weighted scores.

### How do the scorecards show chapter coverage?

New HTML scorecards show the local sample size against all eligible units
when sampled results are present. Resuming a verified older export preserves
its original display, which may omit this count.

The local SVG shows a provisional or otherwise restricted status below
the affected bar. When no observed score is available it says
`Not observed` and shows any recorded bounds without drawing a zero bar.
An otherwise compatible resume preserves an exact earlier SVG, which
may lack those labels. Consult the saved report for its score status.
This does not relax source bindings for native runs.

When a single-work local chart contains repeated printed headings, it prefixes every chart label with its displayed local order. The report retains the original headings and unit IDs.

For multiple drafts, `render_chapter_comparison_svg` requires distinct
series names and unique, nonblank labels within each series. It matches
exact labels, not array positions. The denominator is the union of
supplied labels: chapters omitted from every draft cannot be counted.
The header counts how many labels are present in every draft and how
many have observed scores in every draft, including provisional scores.
`Not supplied` means no result for that label; `Not observed` means
the result has no score. Neither is a zero. Check the underlying scope
and status before interpreting differences.

Standalone chart rows use numeric `lower`, `observed` and `upper` values
in ascending order from 0 to 100. For a supplied chapter without an
observation, use `score: null` and optionally provide `unobserved_bounds`
with just `lower` and `upper`. The renderer rejects Boolean or text scores,
contradictory bounds and incompatible control and score statuses. A
`SCORED` status requires an observation.

### How much could omitted chapters change the comparison?

Use `chapter_difference_bounds` for an equal-weight sensitivity check.
Give both drafts the same complete set of correspondence keys, including
chapters missing on both sides. Values are local result mappings or
`None` for an omitted chapter. For example:

```python
from hbqrs.chapter_sensitivity import chapter_difference_bounds

original = {"opening": {"score": {"lower": 68, "observed": 70, "upper": 72}},
            "ending": None}
revision = {"opening": {"score": {"lower": 77, "observed": 78, "upper": 79}},
            "ending": None}
check = chapter_difference_bounds(original, revision)
assert check["remaining_mean_to_tie"] == -8
assert check["full_mean_bounds"] == [-47.5, 55.5]
```

The revision gained eight points on the opening. Losing eight on the
ending would erase that gain at the observed scores. The wider range
also allows for the opening's recorded bounds. Positive differences
favor the revision. Compare the tie threshold with `remaining_mean_bounds`
to see whether it is feasible at the paired point estimates.

The helper uses 0–100 for omitted scores, retains known scores on the
other side and uses any supplied `unobserved_bounds` for null scores.
It reports no paired estimate without joint observations, and no tie
threshold without both paired and remaining chapters. Restricted numeric
scores are rejected. Check status, scoring conditions and correspondence
yourself: keys cannot establish that texts align or that the roster is
complete. These are arithmetic limits conditional on supplied intervals,
not confidence limits, a whole-work score or a readiness decision.

When creating a composite-score profile with `init-score-profile`, pass the same
`--segmentation-version` intended for the long-form run (default 6). The
profile records unit IDs, not the segmentation version itself. Creation uses
the same UTF-8-sig decoding and retained line endings as the runner. A profile
created by an older version from CRLF text can contain mismatched unit IDs;
for a new workflow, regenerate it from the original text. Preserve an existing
run and its frozen profile rather than rewriting its history.

Batch manifests may set `segmentation_version` to 6, 7, 8, 9 or 10 in `defaults` or override it per job. The option controls that job's long-form route plan and, for long-form jobs, its grading workflow. For single-workflow jobs it affects routing only. Omission preserves existing behavior and saved workflow versions. Explicit choices are recorded in batch configuration, so changing or adding one to an existing batch is rejected; start a new batch for a different scope.

Direct `longform` workflows can opt in to the existing Codex V8 tools-off receipt condition with `--codex-receipt-policy codex_native_rollout_agents_observed_v8 --codex-model-catalog PATH --batch-attempts 1 --attempt-lifecycle-policy terminal_sidecar_v1 --structured-reasoning high --judge-reasoning high`, using provider `codex`, model `gpt-6.1-sol`, an explicit `CODEX_HOME`, and the exact qualified tools-off catalog. Route, map, global/local judging and synthesis use that condition; the outer workflow binds the local instruction and catalog inputs and checks them again before each dispatch. This V8 condition records the global AGENTS instructions and environment as an augmented input, not an instruction-free measurement. Its receipts record observed native behavior; they do not prove the backend model, every possible enabled tool or the physical number of transmissions. Structured starts are retained even after an error or semantic rejection and cannot be silently resent. Preserve those attempts and investigate ambiguity separately. Existing workflows keep their original configuration; switching policy requires a fresh workflow. When stderr is empty, a recognized Codex JSON terminal event can identify a selected-model capacity failure in the error summary; unknown event text is not copied into that summary. This diagnostic does not establish a reset time or change attempt retention and retry rules.

For Python callers, `run_longform_judge` also accepts an optional `before_provider_attempt` callback with the V8 policy and `binary_workers=1`. It receives a structured-pass name or binary scope, provider/model/effort, attempt, output path, and the exact effective prompt and provider-schema text, byte lengths and SHA-256 hashes. The callback runs before the corresponding provider process is started; if it raises, that dispatch does not occur. An external serial owner can use the callback to record each new request, but the callback itself does not provide locking, quota accounting, provider settlement, or proof that a request was sent. Structured passes write their native-start marker before invoking it, so a failure there retains that attempt and requires reconciliation rather than a resend. Binary passes invoke it before writing their attempt-start record. Callback-enabled workflow configuration records the policy, so resuming without a callback or adding one to an existing workflow is rejected. The caller must supply an appropriate callback on every resume; the workflow cannot verify the callback's code or external accounting. Existing workflows without a callback are unchanged.

Batch manifests can opt in at `defaults` with `codex_receipt_policy: codex_native_rollout_agents_observed_v8` and `codex_model_catalog_path: PATH`. The path may be relative to the manifest. Provider must be `codex` and model `gpt-6.1-sol`; the opted-in defaults use high reasoning and one attempt, and explicitly incompatible settings are rejected. This applies to routing as well as long-form and single-workflow judging. The batch binds the same home, instruction, catalog and source condition across its jobs and checks it before dispatch. Existing batch configurations cannot be changed to or from this policy on resume; use a new batch rather than relabeling prior results.

Fresh single-workflow batch jobs now write their generated task contracts in the canonical JSON byte format required by the scorer, and honor `defaults.workflow: single` when creating a route plan. On resume, a saved route plan retains its recorded execution mode. A pre-existing noncanonical contract is preserved and rejected instead of being rewritten; use its original compatible runtime or a fresh output scope rather than altering saved evidence.

## Exact confidence-median projection

The opt-in `hbqrs.confidence_median_exact.project` recomputes role-level lower weighted medians from the same materialized modules, bundle, verdict bank and task contract used for scoring. It sums the compiled binary64 weights exactly, selecting the lower confidence on an exact half-weight tie. This is a descriptive, uncalibrated projection: it does not verify input provenance or alter canonical scores, existing v2 reports, frozen receipts or historical replay. Pass the projected verdict bank when comparing a separately defined candidate.

## Experimental comprehensibility ranking

For research on comprehensibility, `python -m hbqrs.experimental_comprehensibility SCORE_REPORT.json` produces an **opt-in experimental ranking feature** from the seven `core.coherence_and_comprehensibility` questions in an existing scored report. It weights each assessed YES by its reported confidence and each assessed NO by one minus confidence, omits unassessed questions, and returns a 0–1 projection and an exact fraction. It requires the seven questions to occur once in one domain, a scored report and valid hard gates. It can read a standalone seven-question report or the matching domain of a larger report; other criteria and penalties are not included in this projection. Inputs remain the caller's responsibility and are not authenticated by the tool. An all-unassessed or zero-weight set returns null. Reports with different question IDs cannot be used directly: for example, an older Stories in the Wild full-rubric report contains none of these seven questions. In a saved-data compatibility check, this feature exactly reproduced the frozen fractions for 216 scored stories across CoheSentia, Plot-guided and Next Chapter; one additional Next Chapter report had no usable frozen projection. This checks implementation compatibility, not independent human validation.

**Confidence input matters.** The default permissive scorer substitutes `0` when a verdict omits confidence. For this projection, a `NO` with confidence `0` contributes `1`, so a missing value can look like a strong positive signal; the score report alone does not distinguish an omitted value from an explicitly supplied zero. Prefer scoring with an appropriate strict import admission policy, whose verdict schema requires explicit confidence, or inspect the original verdicts. The projection CLI warns on standard error when the report does not record strict import admission. A recorded admission is a claim in the input report, not authentication, and strict structure does not make confidence calibrated. Library callers must check input provenance themselves.

The result also identifies each question as `ASSESSED`, `NOT_APPLICABLE`, or `CANNOT_ASSESS`. The same number of assessed questions can refer to different questions, so use this information when interpreting comparisons. Matching assessment patterns alone do not establish comparable context or calibrated scores. This is an additive output field; the projection calculation and policy are unchanged.

To compare two such reports on the questions both assessed, run `python -m hbqrs.experimental_comprehensibility LEFT.json --compare RIGHT.json`, or call `compare(left, right)`. The optional diagnostic requires the same reported weight for each shared question and returns exact fractions, assessment states, and the shared question IDs. No common assessed question, zero common weight, or mismatched weights gives a status and null values instead of a comparison. The CLI hashes both input files and warns separately when either lacks strict admission. The one-report operation is unchanged.

This is a sensitivity analysis, not a cohort ranking: different pairs may use different subsets, so comparisons may be non-transitive. A shared subset can omit important questions, and matching weights do not establish comparable contexts, judges or calibrated confidence. In 216 saved usable reports, 145 omitted at least one criterion; restricting pairs to their shared criteria changed some orders. See the [assessed-question sensitivity](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-comprehensibility-assessment-mask-20261217/README.md) for counts and limitations.

This is not a replacement for the canonical score, a calibrated probability, a reader judgment, or a full-work evaluation. It is sensitive to the judge's stated confidence and can even reverse the apparent YES/NO direction when confidence is below 0.5. We observed better within-language reader-order agreement on two IDEST comprehensibility screens, including a reserved within-source sample, but results varied by language and neither sample establishes independent-source validation. On other tasks confidence weighting did not reliably improve results. See the [IDEST holdout](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-idest-comprehensibility-holdout-20261214/README.md) and [matched comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/competitor-interim-20261214/README.md). Do not apply thresholds or compare projections across different question sets, weights, judges or tasks as though they were calibrated scores.

## Experimental direct tabletop-backstory playability

`hbqrs.direct_playability` exposes the exact direct prompt and 1–7-or-null
response format used in the two [Ludic backstory comparisons](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/ludic-pooled-playability-20261217).
Call `prepare(backstory)` to obtain prompt and schema bytes, or
`evaluate(backstory, evaluator)` to invoke a caller-supplied evaluator once and
validate its returned UTF-8 JSON. The evaluator receives `(prompt, schema)` as
bytes and must return response bytes. Invalid responses raise
`PlayabilityResponseError`; this helper does not retry or contact a provider by
itself. The caller owns transport, authorization and provenance. Returned hashes
identify local bytes, not provider identity or proof of what a model received.

This is an **optional research comparator**, not a canonical CWR score or an
overall writing-quality rating. On 62 previously assessed backstories from one
tabletop dataset, the studied direct prompt had higher expert-ordering credit
than the nine-question character-sheet rubric, including within generator.
The judgments and expert means are dependent, the targets differ, and neither
independent-source confirmation nor general superiority is established. The
standalone score provides no diagnostic evidence; retain rubric findings and
review them in the context of the actual game and character. Model, account,
settings and context differences can change results.
