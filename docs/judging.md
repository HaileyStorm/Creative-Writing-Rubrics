# Running a headless judge

`cwr judge` compiles one text artifact into a bundle, validates and checkpoints each batch of verdicts, then writes a deterministic score. It supports OpenAI-compatible endpoints, authenticated Codex and Grok Build CLIs, and the Windows Nous tool-free bridge. A frozen task contract may add weighted author goals and objective binding requirements without conflating them.

`hard_gate_status` is objective eligibility; `coverage` is the weighted assessed share; `final_score.observed` is the assessed-applicable score after capped penalties; and `lower`/`upper` are unresolved-evidence bounds, not confidence intervals. A `VALID` status can occur with no configured hard gates or only `NOT_APPLICABLE` gates; inspect `hard_gates` to see what was assessed. Results belong to their judged scope: chapter and scene diagnostics do not average back into a manuscript. [Benchmarking](benchmarking.md) defines the report fully.

## Local OpenAI-compatible endpoint

```bash
cwr judge draft.txt \
  --bundle prose.scene \
  --provider openai \
  --base-url http://127.0.0.1:8000/v1 \
  --model local-model \
  --output-dir ../cwr-runs/draft-scene
```

The endpoint may be llama.cpp, LM Studio, Ollama's OpenAI-compatible API, or another `POST /v1/chat/completions` service. Put its key in an environment variable named by `--api-key-env`; the runner never writes it. The endpoint must report its effective model. A known canonical alias needs reviewed `--allow-model-mismatch`. For non-loopback URLs, the runner discloses the destination and each input's path, byte count, and SHA-256 hash, then requires `--allow-remote`.

## Codex CLI

```bash
cwr judge draft.txt \
  --bundle prose.scene \
  --provider codex \
  --model gpt-5.6-sol \
  --reasoning medium \
  --allow-remote \
  --output-dir ../cwr-runs/draft-scene-sol
```

The runner asks Codex to ignore user configuration and rules, use a read-only sandbox, and disable the listed shell, agent, app, web, and other features. Those flags alone do not establish that the native runtime advertised or enabled no tools: behavior can vary with the CLI and model. The default launch is ephemeral; native receipt policies retain a session for their evidence. The artifact is sent on standard input and the response must match `schema/hbq_judge_response.schema.json`; reported provider, model, and reasoning must match the request. For the separately opted-in V8 receipt and its limits, see [Benchmarking](benchmarking.md#explicit-global-instruction-augmented-receipts-for-new-runs). Use `--strict-ai` for AI-generated or AI-modified artifacts when the stricter prefix applies.

Repeat `--context brief.txt` to provide declared evidence, including a stated creative goal when it is relevant. The core intended-effect criterion asks whether the work produces its principal effect. An explicit author or task statement and a reader's interpretation of the effect the work invites are different kinds of evidence; label the latter as an interpretation, not a known author intention. If the principal effect cannot be identified well enough to assess, `CANNOT_ASSESS` can be appropriate. This is guidance for interpreting results, not a new scoring rule or a guarantee that the judge will follow it. Review the evidence and reasoning, and do not treat inferred intent as a binding task requirement.

For the dialogue criterion asking about implication, pressure, **or** withheld meaning, assess the stated alternatives in the scene. Explicit speech can carry pressure; lack of hidden subtext alone does not establish failure if the relevant pressure is present. Whether the scene calls for it and whether the dialogue carries it remain matters of judgment. Explain the relevant evidence rather than treating the criterion name as an extra requirement. This guidance does not change scoring or guarantee that a judge will follow it.

## Grok Build CLI

```bash
cwr judge draft.txt --bundle prose.scene \
  --provider grok --model grok-4.6 --reasoning high \
  --grok-bin grok --allow-unattested-reasoning \
  --output-dir runs/grok-scene --allow-remote
```

Grok runs once with no memory, subagents, planning, web search, or tools. The supported adapter was capability-tested against Grok Build CLI 1.0.5: `grok-4.6` is accepted only when the CLI reports the single `grok-4.6-build` usage key. Reasoning is not independently attested, so it fails closed unless `--allow-unattested-reasoning` is explicit. Opted-in receipts record `reasoning_attested: false` and remain supplemental evidence. Other mappings fail closed until tested.

## Nous tool-free bridge (Windows)

```powershell
cwr judge examples/sample_scene.md --bundle prose.scene \
  --provider nous --model deepseek/deepseek-v4-flash-0731 --reasoning max \
  --allow-unattested-reasoning --output-dir runs/nous-scene --allow-remote
```

Nous is available only through the canonical Windows launcher, which provides the shared provider lock, persistent HTTP-402 stop marker, key-safe launch, sealed evidence, and a zero-tool contract. The adapter allows only `deepseek/deepseek-v4-flash-0731` or `deepseek/deepseek-v4-pro-0813`, both at `max`, and records a fresh request, result, evidence root, and serialization proof per attempt. Because the provider may omit effective reasoning, it fails closed without the same explicit provisional opt-in. It is supplemental evidence, never a GPT-5.6 study replacement.

Evidence is typed: an `exact_quote` must be a nonblank contiguous substring of the artifact or an explicitly supplied `--context` file before checkpoint acceptance. The model-facing frozen task-contract and bundle-profile blocks are not literal quote sources; use `summary` for relevant support drawn only from those declarations. Questions and judge instructions are not evidence sources. New direct `cwr judge` runs and `cwr render-judge` can opt in to `--clarify-quote-sources`, which adds this guidance to a separately versioned prompt. The default and historical prompts stay unchanged. On resume, an opted-in run retains its recorded version; it cannot be silently upgraded or downgraded. For independent verification of an opted-in run, include its exact `prompt_rendering_version` in the frozen execution contract. Batch and long-form workflows retain their existing prompt selection and do not expose this option. Current fresh judge runs normally convert out-of-source quotes to summaries with an audit record; strict callers can reject them. The model-facing schema uses `kind` plus nullable wire fields for strict Structured Outputs, then stores a compact normalized form. Older normalized `quote` verdicts still score.

Quote validation checks whether the text occurs somewhere in the artifact or supplied context. It does not verify that the free-text `reference` names the correct location, that a quote supports the verdict, or that a summary is accurate. Review the source and reasoning when those details matter; a validated quote is not proof of a correct judgment.

New runs record `response_json_policy: unique_keys_finite_v2` in their configuration.
They reject repeated JSON object keys, including equivalent escaped spellings,
and non-finite numeric values, including overflow from numeric exponents, before
schema validation. A run recorded under `unique_keys_v1` retains that policy,
including its historical treatment of non-finite values. A run created before
either policy retains its original last-key decoding when resumed or independently
replayed. These replay rules do not certify that the original responses lacked
duplicate keys or non-finite values. When preparing a frozen
execution contract for `verify_binary_run`, include the same
`response_json_policy` in its `execution` object for a new run. Verification
rejects a mismatch between the frozen contract and the run configuration.
Also copy the run's recorded `selector_policy` into that object exactly. New
runs normally record `exact_selector_unique_definitions_v4`. For a genuinely
older run whose
configuration has no selector policy, leave the frozen field absent: the
verifier interprets that absence as historical permissive selection. An absent
field does not match a new run that records the exact policy.
During replay the verifier distinguishes JSON booleans from numeric 0 and 1
when comparing reconstructed configuration, checkpoint batch numbers, verdicts
and score reports.
Numerically equal integer and floating-point representations remain compatible.
The verifier reads its locally generated run manifest, inspected checkpoint
objects, `score.json` and `score.v2.json` using unique-key, finite JSON parsing. A previously accepted score file with
duplicate keys or non-finite values is rejected as ambiguous; this does not
change the recorded model-response parsing policy or rewrite saved bytes. The verifier also rejects duplicate object keys in
its generated `verdicts.jsonl` records; the historical policy for raw model
responses is unchanged.
Neither the manifest nor this check authenticates a provider response by itself.

For a new binary `cwr judge` run, pass
`--verdict-admission-policy strict_import_v7 --attempt-lifecycle-policy terminal_sidecar_v1`.
It applies the same checks as strict import v7 to each normalized batch before
accepting it. For a selected task-contract v2 absence gate, it rejects
NOT_APPLICABLE without converting it to another verdict. A failure of this
admission check retains the raw response and settles that attempt as rejected.
It stops the run; the existing attempt is not resent on resume, even when a
retry allowance remains. Other response failures keep their recorded retry rules.
The default binary behavior is unchanged.

Resume inherits the recorded policy and cannot add it to an existing run.
For independent `verify_binary_run` replay, copy `verdict_admission_policy` into
the frozen `execution` object when the run records it. Replay revalidates the
accepted responses under the same policy; a historical run leaves the field
absent. Source-pinned runs still require their original runner bytes.
New long-form workflows bind the same response JSON policy across route, map, synthesis and
binary judging passes. A prior workflow keeps its recorded policy, including
for its not-yet-started passes. If a resumed workflow and an existing binary
pass record different policies, resume stops for review instead of switching
either policy silently.

For a new long-form workflow, pass `--verdict-admission-policy strict_import_v7`
with `--attempt-lifecycle-policy terminal_sidecar_v1 --batch-attempts 1 --binary-workers 1`.
The workflow applies v7 to both whole-work and local binary judgments. Its
recorded route-plan transform preserves the `absence` method for scoped v2
requirements, so the binary judge receives v2 absence guidance and admission
rejects NOT_APPLICABLE. V1 task contracts and workflows without the opt-in
retain the previous structural-constraint transformation. The policy does not
change route, map, or synthesis admission.

The workflow and its binary runs retain the policy on resume, including for
scopes that have not started. Resume rejects a conflicting parent or child
policy rather than changing it. An invalid v7 verdict stops the workflow
without a resend. For offline verification, include the binary run's recorded
`verdict_admission_policy` in the frozen execution object with its persisted
long-form scope proof; verification checks that the two agree.

Use `--task-contract contract.json` when a brief affects scoring or eligibility. It must match the schema for its contract version (`schema/hbq_task_contract.schema.json` for v1 or `schema/hbq_task_contract.v2.schema.json` for v2); `weighted_goals` affect the task-domain score, while only atomic, objective, explicitly non-negotiable `binding_requirements` become gates. Context, preferences, aspirations, and inferred intent never do. The contract also works with `cwr compile`, `cwr render-judge`, and `cwr score`. `--temperature` is OpenAI-compatible only; `--reasoning` is for Codex, Grok, and Nous, with unsupported combinations failing.

For fresh v4 and v5 `judge` runs with a task contract, a bundle whose declared
artifact type and scope match the contract is accepted directly and recorded
as `declared_bundle_match_v1`. This checks the declarations; it does not prove
that an artifact really has the stated scope or that every criterion is useful.
An intentional mismatch can still use a reviewed-v1
`--scope-compatibility-override` bound to the artifact, contract and bundle.
`cwr longform` retains its separately validated route-plan proof. Existing runs
retain their recorded compatibility evidence and cannot silently switch it.


A bundle's allowed scopes describe where it can be used; they do not select
the actual scope of a particular artifact. When the task supplies that scope,
use the contract's `context.declared_scope` and background to describe it.
For example, section headings in one standalone story need not make the
evaluation a multi-chapter sequence. The
[story-scope example](../examples/task-contract-story-scope/README.md) renders
two existing questions separately. The judge still interprets applicability;
a declaration does not force a verdict, and an absent contract does not
establish the intended scope.

Historical v1-v4 runs retain byte-exact legacy replay only. If an older direct-run study needs fresh execution under the current prompt or v5 terminal accounting, create a versioned successor with its applicable scope binding and new runtime, prompt, and manifest commitments. Do not rewrite or relabel the predecessor's scripts or evidence.

Use the lowest reasoning level that handles the evidence reliably: Sol Medium for structured binary batches, Sol High for routing, long-range mapping, ambiguity, and synthesis, and Luna Max for broad passes followed by stronger deterministic or Sol review. A fake local endpoint proves transport and resume, not literary judgment quality.

## Batches, subsets, and resume

The default batch contains 12 independent leaves. Increase `--batch-size` to reduce repeated context on a capable model, or lower it when an endpoint has a small context/output limit. To smoke-test or investigate a subset, repeat `--question-id`:

Each binary batch gets at most three provider attempts by default. `--batch-attempts N` changes that positive bound. Failed transport, JSON, schema, or exact-quote validation attempts are retained under `responses/rejected/`; they are auditable but never accepted into the checkpoint chain or score.

For a fresh, high-consequence run, opt into terminal attempt accounting:

```bash
cwr judge draft.txt --bundle prose.scene --provider codex --model gpt-5.6-sol \
  --allow-remote --attempt-lifecycle-policy terminal_sidecar_v1 --output-dir ../cwr-runs/terminal
```

The runner writes an immutable `start` sidecar immediately before every provider send and a `settled` sidecar after one terminal outcome: accepted, retryable provider failure, nonretryable provider failure, structured provider refusal, or schema/quote failure. Sidecars contain hashes and typed state, never response prose. A start without a durable rejection or checkpoint is intentionally ambiguous: resume stops rather than sending again. If an operator establishes that it should consume the attempt without recovering a response, reconcile it explicitly and locally (this makes no provider call):

`cwr longform` accepts the same opt-in `--attempt-lifecycle-policy terminal_sidecar_v1`; it binds that policy into the workflow and forwards it to every whole-work and local binary run. Its pre-contact disclosure always retains a deliberately conservative catalog-wide ceiling. It reports exact compiled global/local positions, batches, and maximum sends only when the global bundle, task contract, and local unit set are all fixed before routing; otherwise that field is `null` with a typed unavailable reason rather than an estimate labeled exact.

```bash
cwr reconcile-attempt --output-dir ../cwr-runs/terminal --batch 1 --attempt 1 --count-as retryable
```

Use `--count-as nonretryable` only when the provider attempt must permanently stop that batch. Reconciliation records that no response was recovered; it never pretends an unsent request succeeded or fabricates a model result. This policy is a new v5 run format only. Historical v1-v4 runs and their replay bytes remain unchanged.

```bash
cwr judge draft.txt \
  --bundle prose.scene \
  --provider openai \
  --model local-model \
  --question-id craft.narrative.scene_construction.purpose \
  --output-dir ../cwr-runs/smoke
```

If a run stops after a completed batch, repeat the same command with `--resume`. Resume fails closed if the artifact, context, prompts, bundle, question selection, model, or provider settings changed.

A selected-question run writes `diagnostic.json` with status `DIAGNOSTIC_SUBSET`; it does not write `score.json`. This prevents a smoke test or chapter-local selection from masquerading as a complete bundle score. Keep and compare the individual verdicts; never average diagnostic subsets.

Use `--dry-run` to write the manifest and print the disclosure without contacting the provider. A dry run can later be continued with `--resume` and the same settings.

New runs of bundles with a declared profile include that profile in the judge prompt as untrusted evaluation data. When the profile names a module and a known profile, the selected module-specific rules and shared profile metadata are included; unresolved module profiles are marked unavailable. The disclosure shows the context and its hash, and the run configuration binds that hash. Existing runs retain their recorded prompt behavior on resume; they are not silently upgraded. This supplies the selected rules to the judge, but does not establish correct interpretation or override an explicit task. The `default.haiku` and `poetry.haiku.contemporary` bundles are version 2: their multi-stanza metadata follows the contemporary profile instead of requiring 5–7–5. The separate strict 5–7–5 bundle is unchanged. Historical version 1 inputs remain available in Git history and should be retained for reproducing old runs.

## Run directory

Keep private run directories outside a public source checkout. The chosen output directory contains:

- `run.json`: input hashes and non-secret provider settings;
- `response.schema.json`: the strict model-output contract;
- `verdicts.jsonl`: validated, resumable leaf verdicts;
- `responses/`: ordered, hash-linked batch checkpoints, exact gzip-compressed prompts, provider metadata, and normalized output;
- `score.json`: the deterministic HBQ-RS report for a complete bundle; or
- `diagnostic.json`: verdict counts and selection metadata for a selected-question run.

The directory can contain quoted source excerpts. Treat it with the same privacy as the artifact. Nothing is uploaded by the runner except the declared artifact, declared context files, question batch, and judge instructions. When a task contract is active, the model-facing evaluation data also includes its artifact kind, declared scope, completion status, background, constraints, audience, preferences, priorities, applicable weighted goals, and binding requirements; those fields are part of the outbound disclosure and prompt commitment.

For authorization-sensitive tasks, use existing `context.background` and
`context.constraints` to state the requested operation, permission to invent or
alter, and reference basis when the supplied brief establishes them. Retain the
source reference or exact instruction alongside each statement; leave unsupported
facts unknown or unspecified. Fictional genre alone does not establish permission
or a source-fidelity obligation. An empty `binding_requirements` list does not
remove constraints expressed in the brief. Visible brief compliance and fidelity
to an unavailable source are different evidence questions; see the
[saved-context diagnostic](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/4adf6ecf07658c1e31b1c99be805d2b410243d4f/evaluation-results/hbq-lamp-applicability-development-20261020/README.md#authorization-and-conditional-applicability-follow-up).

Before publishing an evaluation of private material, review the entire report and its context for information that could identify or reveal the source. Quotes, notes, evidence summaries, references, task-contract fields, local paths, and run metadata can all contain private details; removing quotes alone is not sufficient. Redact or omit sensitive fields and consider what the remaining verdicts and breakdowns reveal together. Keep the original report private, and publish only the material appropriate for the intended audience.

## Review the recorded judgments

To read the judge's questions, notes and evidence together, compile the same
bundle used by the run, with the same task contract and weight profile if any:

```bash
cwr compile prose.short_form --task-contract contract.json -o compiled.json
python -m hbqrs.editorial_findings --compiled compiled.json \
  --run ../cwr-runs/my-run/run.json --verdicts ../cwr-runs/my-run/verdicts.jsonl
```

Use the bundle ID, catalog revision and contract that actually produced the
run. The view checks the compiled bundle and run configuration hashes and
question identities; it does not authenticate the verdict file or verify the
judge's evidence. It shows NO, CANNOT_ASSESS and missing judgments first,
with counts for every state. Add `--include-yes` to show YES observations,
or `--json` for all selected observations, including NOT_APPLICABLE.
Supplemental questions remain labeled by role; a NO is not automatically an
error or an instruction to revise. Review the specific question, note and
evidence in context. This is an optional presentation of existing judgments:
it does not change the score, establish human alignment or generate advice.
Its output can contain private source excerpts and should be handled like the
run directory.

To check which questions were flagged consistently, compare existing readings
of the **same draft**. This is a local operation; it does not request another
judgment or vote on a replacement score.

```bash
python -m hbqrs.editorial_findings --compiled compiled.json \
  --run first/run.json --verdicts first/verdicts.jsonl \
  --repeat second/run.json second/verdicts.jsonl
```

Add another `--repeat RUN VERDICTS` for each further reading. For example,
`NO in 1/3 readings: YES / NO / CANNOT_ASSESS` means only the second judge
response flagged the question and the third could not assess it. The display
shows every question marked NO at least once, including those marked YES or
NOT_APPLICABLE in the first reading. Notes from later NO judgments identify
their reading number. Counts by state and default evidence belong to the first
reading. A missing record stays MISSING and still occupies its input position.

The text view groups repeated NOs separately from YES/NO conflicts and
NOs with gaps in assessment or applicability. It also shows missing or
unassessed readings and YES/NOT_APPLICABLE changes even when no judge
flagged a problem. For example, `YES / MISSING` means the second reading
provides no comparison. Each question appears once. Only consistent YES
observations require `--include-yes`; consistently inapplicable questions
remain available in JSON. These groups do not alter scores or JSON states.

Add `--conflict-evidence` to see both sides when a question received
**both YES and NO**. For example, if the first reading criticized a
transition and the next found it clear, check whether the readings
cite the same paragraph before deciding what to revise. This adds
later YES notes and evidence and later NO evidence for conflicting
questions only. It can reveal private text. It does not require
`--include-yes` or show later evidence for unanimous strengths.

With `--artifact`, the report compares each YES to the first NO using
the passage labels below, regardless of reading order. In JSON,
`conflict_passage_comparisons` gives the reading numbers `first_no`
and `yes` and their `relation`. Later YES details appear under
`conflict_yes_evidence`, later NO details under `repeat_no_evidence`.
A shared passage may still support different interpretations.
In [four recorded coherence conflicts](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/main/evaluation-results/hbq-cohesentia-repeatability-20261215#did-opposing-answers-cite-the-same-passage),
one pair of readings cited separate passages and one cited overlapping
passages. In the other two, at least one reading lacked a located quote.
When the comparison is unavailable, read the notes and surrounding text
before deciding whether the readings address the same issue.

Add `--repeat-evidence` to inspect the passages behind later NO judgments
alongside the primary evidence. This can expose additional private text.
For example, when the first reading says YES and the second says NO, compare
the two passages before revising. An empty evidence list is reported explicitly.
With `--artifact`, later quotes are located against the same source bytes,
but `--evidence-claims` verifies only the primary reading. To verify explicit
claims for another run, make it primary and supply its own claims.

With both `--repeat-evidence` and `--artifact`, each later NO on the same
question is compared with its **first NO**, even if reading 1 said YES.
For example, `YES / NO / NO` compares the passages in readings 2 and 3.
Only located quotes in the writing count. A quotation in the brief, a
summary or an unresolved location cannot establish that the same passage
was cited. The JSON field `no_passage_comparisons` records `first_no`,
`later_no` and `relation`:

| Relation | What to review |
|---|---|
| `same_set` | Both readings point to the same nonempty set of located spans. |
| `same_span` | At least one exact span recurs. Check the additional passages too. |
| `overlap` | No exact match. The best pair shares at least half the bytes in its union. |
| `small_overlap` | Even the best overlapping pair shares less than half. |
| `disjoint` | The located passages are separate. Read both before editing. |
| `unavailable` | At least one reading has no located artifact quote. |

To check whether repeated praise points to the same writing, add
`--strength-passages` with `--repeat` and `--artifact`. Supply all
recorded contexts as usual. The command includes YES observations in
the text view. For questions marked YES in **every** reading, it compares
each later reading to the primary using the same relation table above.
For example, `disjoint` means the judge agreed on the verdict but cited
different parts of the writing. Review both before deciding what to keep.

JSON adds `yes_passage_comparisons` to those questions only. Each entry
has `later_yes` (one-based reading number), `relation` and
`later_spans_bytes` (distinct located artifact ranges, end excluded).
This option adds no later quotes or notes. Primary claims cannot resolve
ambiguous repeats. A matching set includes only located passages; it
does not imply all evidence was located or the judgments are correct.

Use `--conflict-evidence` and `--repeat-evidence` together for conflict
evidence plus all later NO evidence.
These labels compare source locations, not the reasoning behind a judgment.
Unlocated evidence remains visible. On [13 recurring CoheSentia NOs](https://github.com/HaileyStorm/Creative-Writing-Rubrics/blob/3972df50c4b232f16c2417ad2890bf01f20b282d/evaluation-results/hbq-cohesentia-repeatability-20261215/README.md#do-recurring-criticisms-point-to-the-same-passage),
nine shared an exact span but only six repeated the complete set.

Each run must have a distinct ID. Its verdicts must match its run and judge IDs.
The recorded configurations must match, including the question order, judge,
batch settings and compiled bundle. Only file paths for the artifact, contexts
and task contract may differ; names, byte counts and hashes must match.
With `--json`, `repeat_comparison.runs` lists the run IDs and configuration hashes
in input order. Each finding has `reading_states` and, when present, later
`repeat_no_notes`. With `--repeat-evidence`, `repeat_no_evidence` entries pair
a one-based reading number with that NO's evidence list. The comparison cannot authenticate independent execution,
determine whether a repeated criticism is correct, or establish that a revision
will help. Without `--repeat` the original single-run view is unchanged.

To add exact quote locations, pass `--artifact FILE` and repeat `--context FILE`
for every context in the recorded order. Files must match the run's byte
lengths and hashes. The view reports a unique occurrence as unclaimed, reports
repeated or absent quotes without choosing a location, and does not locate
summaries or legacy untyped quotes.

For Windows text, add `--locate-crlf` with `--artifact` to find unclaimed
quotes that have no literal match. The view tries replacing CRLF throughout
each source with LF or with one ordinary space. It keeps the original quote
and maps a unique match back to the unchanged source bytes. It does not
collapse other whitespace, join sources or repair a failed caller claim.
Literal matches take priority, including ambiguous ones. Multiple projected
matches give no highlight. With `--repeat-evidence` the same rule applies
to later NOs. This display option never changes admission or scoring.

JSON uses `exact_then_crlf_spans_v1` for this option. Look for
`located_crlf_unclaimed` with `crlf_as` set to `LF` or `SPACE`, or
`ambiguous_crlf`. Byte offsets include any UTF-8 BOM; character offsets
exclude it. Caller claims still require the exact policy shown below.

### What else might an edit affect?

Add `--shared-passages` to an editorial findings command with `--artifact`
and any required contexts. The report groups NO judgments citing the
same artifact span in the same reading. Review those questions together:
one revision may affect several findings. The questions, evidence and
scores remain separate. In a [novella comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/main/evaluation-results/hbq-longform-representation-supplement-v1#did-recurring-criticisms-identify-distinct-passages),
seven recurring criticisms pointed to four distinct shared spans.

JSON includes `no_passage_groups` with one-based `reading`, half-open
`span_bytes` and `question_ids`. A group needs two different questions.
Repeating a quote on one question does not count twice. Partially
overlapping passages stay separate. With `--repeat`, the same group
may appear in several readings; one NO in each of two readings cannot
create a group on its own.

For a NO, the report also points to other questions
marked YES in the **same reading** that cite much of the same passage.
For example, a sentence flagged for clarity could also establish voice.
Read both questions before replacing it. A YES can be an observation
rather than praise, and a shared quote does not prove a tradeoff.

The text view lists YES question IDs and the shared artifact byte ranges.
Use `--include-yes` to inspect primary YES observations. The link itself
adds no later YES notes or quotations. JSON adds `shared_passages` only
on linked rows, with one-based `reading`, `yes_question_id` and distinct
`intersections_bytes` as half-open [start, end) pairs. Each pair of
located artifact spans must share at least half their union in bytes.
Titles, other context and unresolved quotes cannot create links.
With `--repeat`, each reading is checked separately; a missing link
does not mean the passage is safe to cut.

In an [exploratory revision comparison](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/main/evaluation-results/hbq-revision-targets-v1#should-a-positive-citation-stop-a-proposed-edit),
11 suggestions overlapped positive citations from a separate review.
Six of those edits helped the targeted issue consistently and three
hurt it. Check what the passage contributes before deciding what to keep.

When considering a revision, verify each relevant finding in context and keep
the original draft. Make changes in a separate copy, then compare it with the
original in your editor or with `git diff --no-index -- original.txt revised.txt`.
A finding is a prompt for judgment, not proof that an edit is needed. Check the
specific problem first. Then reread the passage in context: does the voice
still fit, and can the reader follow what caused the next action? A revision
can pass the targeted question while weakening the passage. Keep the original
if it works better.

To check a caller's claimed location, also pass `--evidence-claims claims.json`:

```json
{
  "policy": "exact_source_spans_v1",
  "claims": [{
    "question_id": "your.question.id",
    "evidence_index": 0,
    "source_id": "artifact",
    "source_sha256": "the run input's SHA-256",
    "start_byte": 12,
    "end_byte": 30
  }]
}
```

Use the question ID and zero-based evidence index, and `artifact` or
`context:1`, `context:2`, etc. A bad claim stays a mismatch even when the same
quote occurs elsewhere. JSON output includes verified or uniquely located
half-open byte and character ranges. Byte offsets include any initial UTF-8
BOM; character offsets count decoded Unicode code points after the BOM, with
line endings and other characters left unchanged. This verifies the quote's
bytes at a caller-specified location. Location mode requires each supplied
verdict's run ID to match the manifest's nonempty run ID; matching IDs do not
authenticate the verdicts as outputs of that run. The check does not verify
the judge's free-text reference, establish what the judge saw, or show that
the quote supports the verdict. The text view quotes supplied text and visibly
escapes line breaks and formatting controls. When a NO or CANNOT_ASSESS finding
has no verified or uniquely located exact quote, it asks you to review the
relevant source text. A missing highlight tells you neither that there is a
problem nor that the text is sound. Review the broader context even when a
highlight is available. Verdicts and scores are unchanged.

## Long-form work

`cwr longform` automates the protocol while keeping every phase inspectable and resumable:

```bash
cwr longform manuscript.txt \
  --brief author-notes.txt \
  --artifact-kind prose_fiction \
  --scope manuscript \
  --wip \
  --provider codex \
  --model gpt-5.6-sol \
  --structured-reasoning high \
  --judge-reasoning medium \
  --binary-workers 3 \
  --html-report \
  --allow-remote \
  --output-dir ../cwr-runs/manuscript
```

The runner selects only from the local catalog, checks the bundle against the declared artifact type and scope, and checks selected module IDs and bundle membership. It does not separately validate each module's scope, so review the selected modules for suitability. It preserves the source while it segments, maps, judges, scores, and reports. The global pass sees the complete source in stable units; every local unit is independently scored by default. For chapter-only substantive units, the automatic local choice uses a unique chapter-only bundle matching the declared artifact type. If there is no such bundle, or the eligible units include a non-chapter, it falls back to the global bundle; multiple matching chapter bundles are rejected as ambiguous. Use `--local-bundle` to select a specific local bundle deliberately and review its scope and criteria. For example, the current `prose.chapter` preset declares `prose_fiction`, so a `manuscript` artifact does not select it automatically. Check the report's local bundle and selection mode. `--binary-workers` overlaps disjoint run directories (maximum 8) without changing coverage. Synthesis may explain evidence but cannot alter verdicts or scores.

Here, “complete source” means the entire text supplied to the runner. It does not
verify that the input contains every volume, chapter, or ending of an externally
published work. For example, a catalog entry can contain only volume one of a
two-volume novel. Check the source edition and its coverage before claiming a
whole-book result; identify partial inputs as excerpts or incomplete works and
supply the corresponding scope and completion status. A complete local-unit
pass or a source hash verifies neither the missing content nor the edition match.

Each scope has one canonical result. The manuscript references its existing chapter result; charts and cards do not rejudge it, and scene diagnostics remain children rather than averages. Parent scopes are judged as parents; smaller scopes locate strengths and problems. Scores and coverage describe the selected criteria and are not automatically comparable across different module selections. A domain with no applicable criteria is shown as not scored, not as 0% coverage; this can occur when a selection omits the domain or its criteria are all not applicable.

Custom evaluator score reports must use numbers, not booleans, for coverage and score intervals. Long-form normalization rejects boolean values in those fields instead of converting them to 0 or 1; missing and null intervals retain their existing meaning.

`--wip` is the explicit shortcut for `--completion-status work_in_progress`. Completion-only whole-work criteria resolve as `NOT_APPLICABLE` rather than failures; evidence that should already exist inside the supplied scope can still be `CANNOT_ASSESS`, and ordinary craft, continuity, applicable requirements, and weighted goals remain active.

For constrained local hardware, `--local-sample-limit N` caps the number of local diagnostics (maximum 64). The whole-work pass still receives the complete source. The report says **sampled** when the selection omits eligible units and **complete** when it includes every eligible unit in source order. Omit the flag and any frozen ordinals to require complete local coverage.

### Optional composite and offline report

The report keeps the canonical whole-work result, domain breakdown, and local trajectory as separate views. A saved hierarchical profile can add a visibly non-canonical headline without replacing any of them:

```bash
cwr init-score-profile manuscript.txt -o weights.json
cwr longform manuscript.txt --brief author-notes.txt --wip \
  --provider codex --model gpt-5.6-sol --allow-remote \
  --hierarchical-score-profile weights.json --html-report \
  --output-dir ../cwr-runs/manuscript
```

The generated starter profile uses 70% whole-work and 30% equal-weight local mean. Edit `global_weight`, `local_weight`, or choose `weakest_unit` as the local reducer. Ordinary units remain equal-weight. If needed, repeat `--unfinished-unit-ordinal` while creating the profile to apply one shared `--unfinished-unit-weight`; `--prologue-epilogue-weight` is another shared class modifier. Arbitrary per-chapter weights are intentionally unsupported.

`--html-report` writes a self-contained offline `report.html` plus a compact `scorecard.html`. The card prints the custom component weights, reducer, and active class modifiers. Render an existing strict report with `cwr render-report report.json -o report.html`; add `--scorecard` for the compact embeddable form. The browser editor previews and downloads a profile locally; it has no network calls, telemetry, storage, or server dependency.

Automatic bundle/module selection is useful for a standalone evaluation. For matched revisions, `--bundle prose.novel` freezes the complete bundle stack, `--task-contract contract.json` freezes the weighted author goals and objective requirements, and repeated `--frozen-sample-ordinal N` flags select the same one-based unit positions in each draft. A contract is artifact-bound, so give each draft a copy with its own `artifact_id`; keep every other contract field identical for a controlled comparison.

Use `--dry-run` to check fixed selections before judging. For example, selecting chapters 1 and 2 is complete for a two-chapter draft and sampled for a three-chapter draft. Positions refer to the segmentation inventory, including any front matter. Selecting an ineligible unit or supplying an inconsistent sampling plan now fails before the route request. Historical resumes retain the saved route prompt even if it called a complete fixed selection sampled.

Generic OpenAI-compatible endpoints receive the strict response schema in the prompt and are validated locally. Add `--openai-structured-outputs` only when the endpoint supports OpenAI's strict JSON Schema response format; Codex uses a schema-constrained response file automatically.

Use `--driving-prompt` when the text was generated from a prompt. The long-form runner builds a source-text sample for route selection; with a remote provider, that sample and the other disclosed inputs leave the local machine. A brief, driving prompt, or sample text can inform route selection and weighted goals, but author taste and subjective intent are not gates. Automatic routing cannot create binding requirements; only atomic, objective, explicitly non-negotiable requirements in a user-supplied, artifact-bound `--task-contract` control eligibility.

### Multiple samples

`cwr batch` is a thin manifest wrapper around the existing runners; it does not introduce a second judging engine. A job may use `workflow: longform` (the default) for global plus multi-part diagnostics or `workflow: single` for one exact artifact score with no redundant global/local pass. One manifest may mix both. `html_report` is long-form-only; set a single job's override to `false` when the shared defaults enable it. Shared defaults such as `batch_size` and `batch_attempts` are frozen into every job's runner configuration. Paths are resolved relative to the manifest file, each job has its own resumable directory, and the same explicit remote-disclosure gate applies:

```bash
cwr batch examples/batch_manifest.yaml --allow-remote
```

Choose exactly one `routing_policy`:

- `individual`: the configured LLM routes and grades every sample independently, with no confirmation pause;
- `shared`: the configured LLM chooses the stack from `shared_route_source_job_id` once, then that validated bundle/module stack is frozen across all jobs. Each artifact still receives its own bounded planning pass for scope, units, and task context before any grading begins;
- `review`: the configured LLM prepares every route first and stops. Inspect `plans/*/plan.json`, optionally add paired `approved_bundle_id` and `approved_module_ids` overrides to a job, then run the same manifest with `--accept-reviewed`.

In `review` mode, every job reaches `PLANNED` before the command returns; no grading starts during that phase. The later `--accept-reviewed` invocation revalidates the complete plan set before any grading begins, then resumes those exact plans. Pass `--resume` as well when continuing a partially graded accepted batch. The runner writes `batch.json` and a self-contained `batch-status.html`, refreshed after each durable transition. The page auto-reloads locally but has no controls that bypass the CLI, no server dependency, no upload path, and no template or theme editor. `--resume` retains the same checkpoint binding rules as the underlying runner.

The workflow directory contains public-facing `report.json`, `report.md`, `local-scores.svg`, and a concise summary; `--html-report` adds `report.html` and `scorecard.html`. Its `.private/` subtree retains source copies, prompts, maps, response checkpoints, exact evidence quotations, and the underlying score reports. Keep the entire directory private unless you deliberately sanitize an export.

`cwr judge` automates binary verdict collection and scoring. Task-question generation and the optional open-review prompts remain separate steps because they answer different questions and must not silently rewrite the deterministic score.

## Curtal and stretched sonnets

Use `poetry.sonnet.curtal` or `poetry.sonnet.stretched` only when that form is selected for the task. The former describes the ten-and-a-half-line curtal form; the latter covers the stretched-sonnet tradition of sixteen or more lines. These are distinct scoring contracts: they replace the standard fourteen-line gate and pressure criterion with variant-specific questions. They are not automatically inferred from source labels, and their scores are not established as comparable to standard-sonnet scores. See the [Poetry Foundation sonnet glossary](https://www.poetryfoundation.org/education/glossary/sonnet).

The `prose.flash` bundle selects the flash-fiction profile: its 300–1,500-word range is recommended guidance, not an exact hard limit. An explicitly binding task requirement takes precedence; the separate drabble profile defines an exact 100-word form.

The `poetry.sestina` bundle provides its traditional end-word permutation as profile context, with variable envoi placement. A supplied task can specify the envoi convention; alternative six-stanza patterns are outside this traditional bundle. See the [Academy of American Poets sestina glossary](https://poets.org/glossary/sestina).

The `poetry.villanelle` bundle supplies the traditional two-refrain and two-rhyme pattern as judge context. A1 and A2 are the first and third lines of the opening tercet; the refrains alternate and close the final quatrain. See the [Academy of American Poets villanelle glossary](https://poets.org/glossary/villanelle).

The `poetry.ghazal` bundle supplies its traditional rhyme-and-refrain convention as judge context. The qafia is the rhyme immediately preceding the repeated radif; both occur in both opening lines and the second line of later couplets. See the [Academy of American Poets ghazal glossary](https://poets.org/glossary/ghazal).

Choose `poetry.rondeau.fifteen_line` explicitly for the fifteen-line, short-refrain convention. Its three stanzas have 5, 4 and 6 displayed lines, including the refrain lines; the general `poetry.rondeau` bundle remains available for other declared conventions. See the [Academy of American Poets rondeau glossary](https://poets.org/glossary/rondeau) and the [Poetry Foundation rondeau glossary](https://www.poetryfoundation.org/education/glossary/rondeau).
