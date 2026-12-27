# Creative-Writing-Rubrics

**CWR 1.4.22 ships HBQ-RS 1.2.1**: a local-first toolkit for turning a review
brief into small, inspectable questions about creative work, then aggregating
the answers deterministically. It supports draft review, critique, model and
dataset evaluation, benchmarking, and synthetic-data workflows without hiding
the rubric, coverage, or uncertainty behind one opaque score. It does not turn
a literary judgment into an unquestionable truth.

This [application release](CHANGELOG.md) shows [how missing grades could
change a repeat comparison](docs/repeat_rank_diagnostic.md#could-missing-grades-change-the-stable-margin).
You can also restrict each pair to [readers who rated both texts](docs/repeat_rank_diagnostic.md#did-the-same-readers-rate-both-texts).
For longer drafts, [trace which questions changed](docs/benchmarking.md#where-do-chapter-and-whole-work-verdicts-disagree)
when a rewrite improves the whole-work score but loses ground in individual chapters.

To explain a zero score, start with the deductions.
Run `python -m hbqrs.decision_readiness score.json --explain-deductions`
to see the points earned before deductions and the questions behind
each penalty. When comparing drafts, you can also check [how much omitted
chapters could change the result](docs/benchmarking.md#how-much-could-omitted-chapters-change-the-comparison).

You can [compare repeated
rankings across methods](docs/repeat_rank_diagnostic.md#do-competitors-cover-the-same-comparisons).
See how each method performs on all its available items and on the
items every method scored twice. You can restrict comparisons to
drafts responding to the same prompt and [see which repeated errors
another method corrected](docs/repeat_rank_diagnostic.md#did-another-method-repair-the-same-mistakes).
If you saved one draft's first score and another's latest score, check
[whether mixing readings changes the winner](docs/repeat_rank_diagnostic.md#what-if-the-drafts-were-graded-on-different-passes).
For edits, [trace which judgments changed](docs/benchmarking.md#did-the-assessment-change-on-repeat-or-when-the-edits-moved)
when the judge read again or the edits switched places.

CWR checks the manuscript map,
task instructions and completion rules before long-form grading. You can
also [verify a saved chapter assessment](docs/benchmarking.md) separately
from the whole work. Reports reject contradictory completion rules.

Use
[visual anchors](docs/visual-anchor.md) to find a word worth inspecting
in an English description. When comparing two edits, check whether
[either improves the original](docs/benchmarking.md#did-the-preferred-revision-improve-the-draft)
as well as which edit wins. The
[repeat report](docs/judging.md) separates consistent criticism from
conflicting judgments and gaps in assessment. Use `--conflict-evidence`
to see the passages behind opposing judgments. With `--repeat-evidence`
and `--artifact`, it shows whether repeated criticisms cite the same
passages. Add `--strength-passages` with `--repeat` and `--artifact` to
see whether unanimous praise points to the same writing.
When comparing drafts, [match the chapters](docs/benchmarking.md)
and check the local results alongside the whole-work score. HTML scorecards
show how many eligible units a sample covers. CWR checks that the route
and work map match the segmented draft when assembling a report and
[reconstructs custom composite scores](docs/hierarchical_provenance_v4.md)
before displaying them. A chapter score cannot stand in for a whole-work
assessment. Reports also reject a `SCORED` label when an observation is
missing or the control gate failed. When comparing saved scores, use
[`--require-matching-weight-audit`](docs/benchmarking.md) to catch differences
in weight adjustments that rounding can hide. The scoring defaults are
unchanged. Study packages retain their own frozen runtime pins.

The current HBQ-RS catalog contains **279 modules**, **2,147 atomic leaves**,
and **88 bundle presets**. Each leaf receives `YES`, `NO`, `NOT_APPLICABLE`, or `CANNOT_ASSESS`;
questions can be sent in batches. Aggregation is code, not another model call. Stable module, question, criterion,
and bundle IDs are the public contract.

## What the public evidence says

The [interim matched competitor comparison](evaluation-results/competitor-interim-20261214/README.md) brings together favorable and unfavorable results, simple baselines, missingness and score saturation. For example, on a selected 51-story PsychDepth subset, CWR agreement was 0.546 versus 0.603 for an adapted psychological-depth judge and 0.594 for word count. On 11 English poems, direct aesthetic appeal correlated more closely with reader appeal than CWR. The seven-criterion confidence projection passed its [within-source IDEST reader-comprehensibility screen](evaluation-results/hbq-idest-comprehensibility-holdout-20261214/README.md), with uneven results by language. It failed a [separate CLEAR reading-ease screen](evaluation-results/hbq-clear-literary-readability-20261216/README.md) against teacher estimates of student reading ease, a different target. A [retrospective tie-break comparison](evaluation-results/tiebreak-simple-controls-20261217/README.md) found that using this projection after a direct-rating tie scored below shorter-text or Flesch tie-breakers in these samples; the intervals for those differences included zero. These are different, exposed or exposure-qualified panels; they do not establish a general ranking or independent whole-system validation.

Two recent matched ordering studies illustrate why the context matters. In a [49-story coherence study](evaluation-results/hbq-cohesentia-coherence-20261215/README.md), the seven-criterion CWR score achieved 0.853 pair credit versus 0.914 for a direct coherence judge on 815 strict human-reference pairs. In a separate [OpenMEVA continuation study](evaluation-results/openmeva-roc-matched-development-v1/REPORT.md), full CWR achieved 0.856 equal-opening pair credit versus 0.708 for a direct overall judge on 38 common strict-reference pairs; only 23 of 25 CWR cases were scored, and the direct ratings were concentrated at their floor. These are different tasks and references, with dependent pairs and limited samples. They are development comparisons, not a general method ranking.
The strongest public evidence is deliberately bounded:

- The [HF32 frozen-candidate pilot](evaluation-results/hbq-hf32-frozen708-human-reference-v1/) closes the 32-work human-reference evaluation. The candidate changed none of the 27 complete HBQ banks. Matched HBQ/TTCW14 correlations use the same 19 works on each separate expert and nonexpert axis; the small signed differences have conditional sensitivity ranges crossing zero. These findings do not support promotion, superiority or a general winner claim.

- The [October Sol measurement matrix](evaluation-results/hbq-measurement-matrix-v1/) brings together the completed contemporary TTCW expert comparison, Dryad and Kyoto reader comparisons, and selected TTCW repeats. These reports distinguish expert references, reader outcomes and model repeatability; availability limits prevent a general winner or alignment-gain claim. The [current results summary](docs/RESULTS.md#october-sol-comparisons-and-selected-repeats) gives matched denominators and links to each report. The matrix regenerates from public aggregates without private texts or ratings.

- The [completed multisample study](evaluation-results/hbq-multisample-repeatability-v1-completed-result-v1/) contains 330 Sol-requested cells: 11 stories, six methods, five repetitions. HBQ showed substantial leaf repeatability but weak descriptive human-reference alignment (`rho = -0.041`), versus about `0.626` for NAPLAN and `0.629` for Cambridge. Its two frozen rubric-version cohorts contain different stories, so this small panel cannot establish a version effect or general ranking. Improving alignment remains active work.
- The [Gray Blood full-book V9 aggregate](evaluation-results/hbq-gray-blood-full-book-qpc24-rebaseline-v9-public-result-v1/) is a settled full-fidelity aggregate for a work-in-progress manuscript, with no sampling: author-original `63.0202` (8 units / 1,817 positions) versus the explicitly labeled GPT-5.6 Pro rewrite `73.2369` (7 units / 1,589 positions), a difference of `+10.2167`. The non-statistical result is diagnostic for this rubric, scope, and frozen design, not a general ranking.
- The original full-rubric [Fresh88 generated-only HANNA analysis](evaluation-results/hbq-human-alignment-v3-fresh88-overlap-analysis-v1/) is negative: across 80 generated stories, final-score Spearman was `-0.0441` and the six-dimension macro was `-0.0361`. Later prompt-level MAE improvements below do not retroactively validate that full-rubric result.
- The [frozen Fresh88 HANNA confirmation](evaluation-results/hbq-human-alignment-optimizer-v5-f20-confirmation-grok-replay-v2-native-json-normalization/) now compares baseline with `broader-nextwave-13-missing_evidence_not_no` across 19 items from the designated held-out split, eight prompt groups, and 38 endpoint-neutral cells: Grok moved from equal-group MAE `1.2569444` to `0.9375` (`25.414%` reduction), while the separate [Sol confirmation](evaluation-results/hbq-human-alignment-optimizer-v5-f20-confirmation-sol-reconcile-v3-final-message/) moved from `1.4267361` to `1.2439236` (`12.813%`). The exact descendant is published as a reconstructable [development profile](evaluation-results/hbq-human-alignment-optimizer-v5-f20-recommended-development-profile-v1/). The frozen local schedule reconstructs the references after checking selection evidence; prior operator exposure is not independently established. This is bounded Fresh88 evidence: endpoints are not pooled, the result grants no runtime dependency or promotion, native contact cardinality is unproven, and the Grok baseline includes two incomplete-coverage cells.
- The subsequent [Fresh96 confirmation](docs/RESULTS.md#fresh96-confirmation-the-retained-smaller-edit-holds-on-sol) tested baseline versus [retained child20](evaluation-results/hbq-human-alignment-optimizer-v10-child20-development-profile-v1/) on 32 items / 16 groups from the designated held-out split with identical frozen payloads across endpoints. Grok MAE fell `28.65%` (`1.04514` to `0.74566`); Sol fell `17.95%` (`1.35009` to `1.10781`). Each improved on 15 groups. A later post-hoc constant-3 control had MAE `0.75000`: almost equal to Grok child20 and lower than Sol child20; it does not test ranking. One Sol baseline coverage flag is false and its numeric score is retained. The exact child20 text is available as an opt-in development profile, not a runtime default. The local frozen schedule contains reference targets; actual prior exposure is not independently established, and these items have since been used. This is bounded prompt-level evidence, not a fresh confirmation or general literary validity; the [development journey](docs/VALIDATION_AND_REPAIR_JOURNEY.md#fresh96-confirmation-smaller-edits-transfer-again) stays outside this README.
- The [CWR-guided revision V9 result](evaluation-results/cwr-guided-revision-gain-v2-live-exec-v9-historical-input-replay-result-v1/) independently recomputes 40 endpoint judgments, including 16 guided-control and 32 arm-baseline comparisons, only from the exact completed external V7 evidence root plus the pinned historical V6 executor. Every guided-control comparison was positive: mean holistic/compact differences were `+2.25`/`+2.25` for Sol and `+1.75`/`+1.50` for Grok. The control received a generic revision instruction without a feedback packet, so this does not establish an advantage over strong generic feedback. In a separate [later-cycle comparison against generic feedback](evaluation-results/hbq-revision-utility-later-cycles-v1/), the two clean roots showed no consistent CWR advantage; direct choices changed with presentation order. Both are small model-evaluated development studies, not human-utility evidence. Endpoints remain separate; Sol contact cardinality is unproven, and neither result establishes a general ranking.

![Multisample repeat variation and descriptive human-reference association](evaluation-results/hbq-multisample-repeatability-v1-completed-result-v1/repeatability-and-alignment.svg)

*Point estimates across 11 stories. Lower repeat variation does not imply better
human alignment. The linked result includes paired uncertainty intervals,
mixed-version limitations, and the coarse score range of the compact anchors.
The earlier [single-story study](evaluation-results/the-part-that-arrives-first-repeatability/established-v4/)
remains available as separate historical evidence.*

These results show what the system can make inspectable today: repeatability,
scope-aware reports, explicit uncertainty, and bounded comparisons. They do
not complete human-alignment validation, establish reader outcomes, or create a
default hierarchy of literary quality.

## Active development and bounded evidence

The live release-facing work is narrower than the historical experiment log:

- [HANNA development and confirmation](docs/RESULTS.md#hanna-prompt-development-and-held-out-confirmation)
  now has endpoint-separated Grok-primary/Sol-validation results, including the
  Fresh96 confirmation summarized above. DSPy and Optuna remain
  development-only and have no production runtime authority.
  The [actual DSPy prompt comparison](evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-expansion-result-v1/)
  reduced TRAIN MAE by `14.90%` on Grok and `12.41%` on Sol across 44 stories.
  The separate [Optuna calibration diagnostic](evaluation-results/hbq-human-alignment-optimizer-v13-train-expansion-v1/CALIBRATION.md)
  measures score calibration, not improved literary discrimination. See the
  results pages for constant-score comparators and mixed rank agreement.
  The latest [rank replication](docs/RESULTS.md#v17-standalone-sol-replication)
  is a standalone Sol TRAIN result. Grok quota exhaustion left its paired run
  incomplete. The later [WPB collection](docs/RESULTS.md#wpb-terminal-collection)
  originally stopped after 89 successful cells and one ambiguous terminal cell.
  The [2026-09-10 snapshot](evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/collection-progress-20260910-v2.json)
  recognizes 127 native cells plus two owner-adopted local-session schema
  recoveries: **129/129**. Cell `0918` completed through the v5 runtime;
  independent replay passed with a documented source-equivalent generated-cache
  exception. Its earlier uncontacted attempt and the cache-deviation evidence remain
  preserved. The activated `-B` route collected fourteen further native results,
  then stopped on a schema failure at `1088`; the eleven later cells have now
  completed native admission and replay.
  The [local schema repair for `0843` was adopted](evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/schema-recovery-adoption-v1.json);
  the [one-character correction for `1088` is also adopted](evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/schema-recovery-1088-adoption-v1.json).
  Its scores, winner and coverage remain unchanged, and no new model call was made.
  The [complete mixed collection has a frozen selection](evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/grok-selection-summary-v1.json).
  Its trained profile wins 10/24 DEV pairs (41.7%), versus 9/24 (37.5%) with
  equal multipliers. DEV selected the profile; it is not independent confirmation.
  Independent replay passed. The [September 12 Sol checkpoint](evaluation-results/hbq-human-alignment-wpb-compact-family-native-v1/sol-partial-checkpoint-20260912-v1.json)
  verifies two local CLI results, `0052` and `0068`, each with recorded exit code 0.
  Local execution failures remain preserved; 127 cells remain and full Sol
  validation is incomplete. Completed cells are excluded from future contact.
- A post-result [WPB length baseline](evaluation-results/hbq-wpb-length-baseline-dev-v1/)
  matched 17/24 DEV preferences by choosing the longer response, compared with
  10/24 Grok and 11/24 Sol for the previously reported compact-family proxy.
  This is selected development evidence, not a full-HBQ comparison or a
  confirmation result.
- [Dryad source and full-HBQ preparation](docs/RESULTS.md#dryad-source-and-full-hbq-preparation)
  adds an audited independent corpus and a frozen 176 TRAIN / 60 DEV / 57
  confirmation split. The [owner-adopted 100-story amendment](evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/baseline-budget-amendment-100-v1.json)
  now selects 70 TRAIN and 30 DEV stories, with all 178 criteria retained and
  2,300 baseline requests per model. It preserves the original plan and follows
  partial model observation; rating outcomes for the 57 confirmation stories
  remain excluded from the reported development comparisons. The source freeze
  computed their human targets in program memory; whether those targets or
  related summaries were seen by people or models, or influenced selection, has
  not been established.
  The [2026-09-10 collection checkpoint](evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/collection-progress-20260910-v6.json)
  records complete Sol collection replay: 100 stories, 2,300 requests and 17,800
  verdicts, retaining 26 complete messages with unknown process exits. Stories
  19 and 42 have coverage 0.8607 and 0.8648, below the unchanged 0.88 floor;
  no stories were filtered out, and full-study admission remains blocked.
  The [September 12 Grok recovery checkpoint](evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/runtime-data-recovery-checkpoint-20260912-v1.json)
  recognizes **279 requests and 2,160 verdicts**: 277 native results plus the
  adopted local recoveries for 70 and 254. Request 266's separate first contact
  passed replay. Request 279's retained native response passed offline recovery
  after a historical schema-path mismatch, with zero new provider calls.
  Original failed terminals remain preserved. At that checkpoint, exactly
  2,021 requests remained; no automatic resend or full-study admission was
  implied.
  The [detailed collection history](evaluation-results/hbq-human-alignment-dryad-full-hbq-analysis-v1/README.md)
  preserves original failures, authorized replacements, earlier snapshots and
  sequencing amendments. In particular, request 221's transport recovery still
  lacks native endpoint/internal-retry proof, the original 773 outcome remains
  unknown, and early Sol requests remain ineligible under the original sequence.
  Allowance assumptions are explicit. Alignment, selection, promotion and
  release claims remain unestablished.
  A subsequent private, provider-free selected-82 analysis completed the
  70-TRAIN/12-DEV comparison after the owner-designated exclusion of 18
  low-coverage DEV stories; it does not make the original 100-story study
  admissible. Both endpoint comparisons had positive point-estimate gains for
  novelty and usefulness, but the frozen paired-bootstrap gain gate failed on
  both, so the fitted candidate was not retained or promoted. The full
  [aggregate-only development package](evaluation-results/hbq-human-alignment-dryad-selected82-development-v1/)
  was redaction-audited against its private source-report hashes for public
  aggregate reporting; this is not product release or full-study admission.

- The [TTCW expert-alignment aggregate](evaluation-results/hbq-human-alignment-ttcw-expert-v1/)
  tests 36 AI stories against three expert judgments on each of 14 creativity
  tests. The all-one HBQ-RS baseline had story-level Spearman `0.7479` on Grok
  and `0.6956` on Sol; the pretarget-frozen trial-15 weights reduced both to
  `0.6904` and `0.6236`, with no within-plot gain. The candidate failed the
  frozen improvement gate and is not promoted. Five Grok responses were
  recovered from saved native sessions without broker envelopes, and the
  author file's eleven assessor index codes are not reconciled with the
  paper's ten participants. The private targets remain private; only the
  redaction-audited aggregate is public, and this is not a general
  literary-validity claim.

- The [dated empirical census and alignment scorecard](docs/RESEARCH_SYNTHESIS.md#empirical-evidence-census-2026-10-01)
  separates expert, trained-annotator, and reader judgments from prose
  samples and repeated model verdicts. It reports 94 usable LAMP triplets
  among 108 frozen source triplets and a conservative 51,968 exact-current-leaf
  verdict occurrences in three independently keyed native cohorts; neither
  is a general alignment or release claim. Older versioned verdicts remain
  preserved for potential exact-leaf reuse.

- [CWR-guided revision gain](evaluation-results/cwr-guided-revision-gain-v6-heldout-result-v1/)
  now includes a four-item held-back comparison. Guided-minus-generic means
  were Sol `+1.00` holistic / `+0.75` compact and Grok `+0.75` / `0.00`.
  This small, endpoint-separated result does not establish general benefit.
- [V14 matched Grok-primary/Sol development results](evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-expansion-result-v1/README.md#what-this-says-about-development-judges)
  and the [separate DEV checkpoint](evaluation-results/hbq-human-alignment-optimizer-v14-dspy-train-pilot-v1/DEVELOPMENT.md)
  are receipt-derived measurements: 88 matched TRAIN cells per endpoint and 26
  DEV cells per endpoint, with exact matched outbound payloads within each
  panel. Coverage and rank readouts differ by endpoint; this supports separate
  Grok-primary development and Sol validation, not interchangeability or speed
  claims. The [historical public-synthetic screen](evaluation-results/hbq-grok-sol-current-matched-v1/)
  remains provider-free pre-execution context only.
- [Flash-Next/Linux planning](evaluation-results/hbq-supplemental-providers-flash-next-v1/)
  and its [portability diagnostic](evaluation-results/hbq-supplemental-providers-flash-next-linux-portability-v1/)
  remain explicit NO-GO evidence pending native Linux execution, identity,
  pairing, and promotion gates.

## Install and try it

From the root of the 1.4.22 source distribution or checkout:

```bash
python -m pip install .
cwr --version
cwr validate
```

For two saved runs of the same draft, see the [editorial comparison instructions](docs/judging.md).
For two readings of each version, [compare individual verdicts](docs/benchmarking.md#which-checks-improved-twice-and-which-still-fail)
to see which problems persisted or appeared despite an unchanged total.
For novels with numbered volumes that restart at Chapter I, use
[`--segmentation-version 10`](docs/benchmarking.md) to keep each volume
heading with its opening chapter. Generate new samples and profiles
when switching versions. Local SVG charts now flag provisional scores.
When comparing two edits, [check both display orders twice](docs/benchmarking.md#opt-in-pairwise-order-dispositions)
to distinguish a repeatable preference from always choosing the first slot.
The optional [experimental comprehensibility ranking feature](docs/benchmarking.md#experimental-comprehensibility-ranking) does not change the canonical score. Use it for experimental relative ranking, not as a calibrated score or a decision threshold.
For a separate, experimental reader-oriented imagery judgment, the [direct poetry-vividness companion](examples/poetry-vividness-direct/README.md) provides a Python interface for a caller-supplied evaluator. It reports a 1–7 result or abstention separately from canonical CWR scores; the linked evidence is mixed and remains development-only.
For a separate coherence judgment, the [experimental direct story-coherence companion](examples/direct-story-coherence/README.md) exposes the studied 0–100 prompt through a caller-supplied evaluator. It remains distinct from CWR scores and its evidence is source-specific.
For an exploratory comparison of how a recurring phrase changes function across two passages, the [direct repetition-pair companion](examples/direct-repetition-pair/README.md) provides a caller-controlled, order-sensitive question. It is not a general quality judgment; its evidence is limited to synthetic examples.

For historical reproduction, the original [CWR 1.3.0 release](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/3d8ebcd7ff5682b9ed117c5c198fb810a9083f35)
is available at its exact revision, but it does not support the newer strict
import and input-policy options shown below. Use the revision and inputs recorded
by each historical study when replaying its results.

From a clone, install development dependencies with `pip install -e ".[dev]"`.
HANNA prompt-development work additionally uses
`pip install -e ".[dev,hanna-dev]"`; DSPy and Optuna remain development-only.
Python 3.10+ is supported. The CLI is `cwr` (with `hbq` as an alias).

Score the included example verdicts, inspect a bundle, or render a
provider-agnostic packet:

```bash
cwr score prose.scene examples/verdicts_example.jsonl
cwr list bundles
cwr show prose.scene
cwr render-judge --bundle prose.scene --artifact examples/sample_scene.md
```

These example paths are relative to a source clone. The illustrative verdict
file covers only part of `prose.scene`, so its score is provisional and the
report lists the missing verdicts. It is not a complete literary evaluation.

A bundle determines which modules and questions are compiled. A module's `kind`
and its prose `activation` recommendation do not automatically add it to a
bundle. For example, `prose.short_form` and `prose.short_story` do not include
`core.coherence_and_comprehensibility`, even though that module is described
as broadly applicable. Run `cwr compile <bundle-id>` to inspect the actual
questions; add a module explicitly in a custom bundle when it is needed.
Adding questions changes the evaluation contract and can change the score, so
do not treat results from different bundles as automatically comparable.

Structured CLI output and run disclosures are UTF-8 when redirected; an
interactive terminal uses its own encoding. Output files are written as UTF-8.

Each domain in a custom bundle must have a distinct `domain_id`. Validation and
compilation reject duplicate IDs because older scorer versions could silently
combine their questions and use the wrong domain points. Each penalty module must
also appear only once: older scorers could deduct the same penalty twice when it
was listed twice. Validation and compilation reject duplicate penalty modules.
Scoring weights must be finite and positive; domain points and penalty caps must
be finite and nonnegative. Validation and compilation reject values outside
these ranges. Reports retain positive weights, active points and domain scores
when ordinary rounding would otherwise display them as zero. Extremely small
active point totals use scaled normalization to avoid overflowing the score.
A custom bundle must explicitly specify a finite
coverage threshold between 0 and 1; its below-threshold status must be
`PROVISIONAL`. Bundles with invalid policies are rejected during validation and
compilation, including when no point-bearing question can be assessed.
To reproduce a historical result exactly, use the recorded scorer revision and
original inputs; for example, the historical Python
`hbqrs.core.score_bundle` API can replay a duplicated penalty when that revision
allowed it. The current `historical_permissive_v1` admission policy preserves verdict
admission behavior; it does not restore an older compiler or scorer. The CLI can
also impose additional weight-profile checks, even with an older scorer revision.

For new normalized verdict imports, use
`cwr score prose.scene verdicts.jsonl --admission-policy strict_import_v2 --verdict-input-policy unique_keys_finite_v1 --auxiliary-input-policy unique_keys_finite_v1`.
The opt-in verdict-file parser rejects duplicate keys, non-finite values,
recursive YAML aliases, non-string mapping keys, and YAML values outside the
JSON data model; YAML merges with duplicate keys are rejected as ambiguous.
It records the parsing policy and SHA-256 of the exact verdict file in
`verdict_input`. The independent auxiliary option applies the same parsing to
the `score` command's task-contract and weight-profile files when supplied,
recording their digests and policy in `score_auxiliary_inputs`; absent inputs
are recorded as null. The options do not cover registry or bundle sources,
other commands, or Python callers that supply already-parsed values. The
default `historical_v1` parsers remain available for replay; they can retain
the last duplicate mapping key.
This rejects malformed records, duplicate or mismatched identities, unsupported
YES/NO evidence, untyped references, and N/A without an activation reason before
writing a report. Omitted questions remain `CANNOT_ASSESS`. The report records
`import_admission`; this validates structure and declared evidence, not quotation
grounding or literary support. For compact maps, strict v2 also rejects a nested
`question_id` that disagrees with the map key. Python callers loading compact
maps can request the same pre-normalization check with
`load_verdicts(path, reject_conflicting_compact_ids=True)`; once a map has been
converted to a list, the original key is no longer available for validation.
If a `strict_import_v2` import has no verdicts, a supplied task
contract still identifies the artifact; it does not supply the missing assessments.
An empty v2 import requires an explicit artifact ID or task-contract artifact ID.
The earlier `strict_import_v1` retains its original report behavior for replay.
Historical imports keep the default
`historical_permissive_v1` behavior and unchanged report semantics. The strict
policy is available in the v2 Python `score_bundle` API and the CLI with either
report version; the historical verdict schema is unchanged. For exact replay,
use the recorded scorer revision as described above.

The experimental `python -m hbqrs.ladder_uncertainty` comparison also accepts
`--input-policy unique_keys_finite_v1` for both the verdict file and any task
contract. Its output records that policy and the original file-byte hashes.
The default historical parser remains available for replay; input parsing does
not authenticate evidence or establish the validity of a candidate policy.

For opt-in comparison of `uncertainty_preserving_ladder_v1` candidate reports,
use the artifact-bound contract API when each full task contract differs only
in its top-level `artifact_id`:

```python
from hbqrs.contract_comparison import compare

result = compare(
    left_report, right_report,
    left_contract=left_contract, right_contract=right_contract,
    comparison_context_sha256=shared_frozen_context_sha256,
)
```

This API supports `historical_v1` aggregation. It checks each contract's full
commitment, the report's scoring-context commitment, equal compiled-bundle
commitments, and equal remaining contract content. These are self-consistency
checks; they do not authenticate provenance or recompute scores. The shared
context digest is the caller's attestation about frozen conditions, including
judge, prompts and source versions, and is not independently verified. Keep the
original report/contract pairs and verify their lineage. Eligibility,
applicability and visible-structure checks still apply; unsupported policies
or differing commitments are rejected. Inputs and standard comparison defaults
are preserved. The comparison retains the historical aggregation's descriptive
bound limitations; it establishes neither statistical confidence nor human
validity or a universal uncertainty envelope.

For a real judge, bring a local OpenAI-compatible endpoint:

```bash
cwr judge examples/sample_scene.md --bundle prose.scene --provider openai \
  --base-url http://127.0.0.1:8000/v1 --model local-model \
  --output-dir ../cwr-runs/sample
```

See [Running a headless judge](docs/judging.md) for Codex, Grok Build, the
Windows Nous bridge, privacy disclosure, contracts, retries, resume, and
full-fidelity long-form runs. Sampling is always explicit; omit
`--local-sample-limit` when complete local coverage is intended.

## How it works

```text
artifact + brief → validated route → frozen task contract → stable map
→ per-leaf verdicts → deterministic score → report
```

Choose a bundle, optionally freeze an artifact-bound task contract, collect
`YES`, `NO`, `NOT_APPLICABLE`, or `CANNOT_ASSESS` verdicts, and score them with
the library. Objective, explicitly non-negotiable task requirements may become
gates; author goals remain weighted questions. Open-ended review can attach
findings, but it does not rewrite scores.

For long-form work, the global result and local chapter/section diagnostics are
separate. The default is full local coverage; an explicit sample is a
diagnostic subset and is labeled as such. Reports preserve observed scores,
coverage, unresolved bounds, evidence scope, and control states rather than
collapsing them into one unsupported quality claim.

For a completed long-form run, `cwr workflow-readiness <output-dir>` reads the
saved score records and displays each scorer status separately from its control
gate. A `VALID` gate can coexist with `PROVISIONAL` scoring when coverage is
low. If an older record or its scorer status is missing, the view reports it as
unknown; it does not infer a status from rounded coverage. It checks each
available score against the report and prints hashes of the files it read, but
those hashes alone do not establish the files' origin or authenticity. The
command does not modify the saved workflow or contact a provider.
For new reads, add `--input-policy unique_keys_finite_v1` to reject duplicate
JSON keys and nonfinite values in the saved report and score files. The view
records that opt-in policy; the default retains historical parsing. Parsing
does not authenticate the files or validate their underlying evidence.

Some scope modules declare context or sampling actions in `modifier_actions`.
Compilation does not automatically apply those declarations or include them
in the judge packet. Review the selected modules and supply the relevant context;
when required evidence is missing, use `CANNOT_ASSESS` rather than treating it as
a failure. With an explicit long-form sample, review and report its coverage.
Without an explicit sample selection or limit, the default evaluates every
substantive local unit.

The optional GUI is an offline helper, not a server or telemetry system:

<p>
  <img src="docs/images/workflow-setup.png" width="72%" alt="Local HBQ-RS workflow setup page">
</p>

Offline reports and scorecards keep the canonical whole-work result separate
from any custom weighted composite:

<p>
  <img src="docs/images/report-overview.png" width="88%" alt="HBQ-RS offline long-form report overview">
</p>

## What is in the box

| Path | Contents |
| --- | --- |
| `registry/` | Modules, generated aggregates, question index, and criterion ownership |
| `bundles/` | Bundle presets |
| `schema/` | Module, bundle, judge-response, verdict, score-report, and review schemas |
| `prompts/judge/` | Prefix, binary, decomposition, pairwise, long-form, multimodal, and import prompts |
| `prompts/review/` | Open-ended critique families; findings do not rewrite scores |
| `src/hbqrs/` | Library and CLI |
| `docs/HBQ_RS_STANDARD.md` | Normative HBQ-RS rules |
| `docs/RUBRIC_BOOK.md` | Human-readable rubric catalog |

Technique-specific model-build modules are optional. Literary judging does not
require them.

## Results, guides, and integration

Start with the [curated results hub](docs/RESULTS.md), which groups the public
evidence by purpose and labels repeatability, full-book comparisons, negative
or no-promotion results, exploratory work, and historical packages. It also
links the detailed preface, HANNA, figurative, L2, structural-audit,
exact-repeatability, and provider-supplement records rather than flattening
every study into this front page.

- [HBQ-RS standard](docs/HBQ_RS_STANDARD.md) and [rubric catalog](docs/RUBRIC_BOOK.md)
- [Using HBQ-RS inside another application](docs/apps.md)
- [Validation and repair journey](docs/VALIDATION_AND_REPAIR_JOURNEY.md)
- [Leaf decomposition policy](docs/LEAF_DECOMPOSITION_POLICY.md)
- [Benchmarking](docs/benchmarking.md), [model training](docs/training.md), and [synthetic data](docs/synthetic-data.md)
- [Palimpsest integration handoff](docs/PALIMPSEST_HANDOFF.md), including its exact-pinned submodule and compatibility boundary

## Boundaries that matter

- Keep the selected bundle and evidence scope appropriate to the task; do not attach every module by default.
- Treat `CANNOT_ASSESS` as unresolved evidence, not as `NO`.
- Keep user taste and post-candidate preferences separate from craft requirements.
- Do not reward length, verbosity, ornament, or bland compliance by default.
- Request concise evidence, not private chain-of-thought.
- Label author-original prose and model rewrites explicitly; public case studies expose only authorized excerpts and aggregates.

Scores are structured evidence, not literary truth. Calibrate before
consequential use.

## Python API

```python
from hbqrs import compile_bundle, load_bundles, load_modules, load_verdicts
from hbqrs import resolve_bundle, score_bundle

modules = load_modules("registry/all_modules.json")
bundle = resolve_bundle(load_bundles("bundles/all_bundles.json"), "prose.scene")
packet = compile_bundle(modules, bundle)
report = score_bundle(modules, bundle, load_verdicts("examples/verdicts_example.jsonl"))
print(report["status"], report["final_score"])
```

## Verification, license, and support

There is no routine unit or integration suite. Use the affected shipped command
for a change to local execution, and build and inspect the distribution when
packaging inputs change or a release is prepared. See [local acceptance](docs/LOCAL_VALIDATION.md)
for the current commands and the limits of each check.

We installed the 1.4.0 wheel offline in a new virtual environment that reused
existing third-party dependencies. Outside the checkout, the CLI resolved its
bundled registry and validated 279 modules, 88 bundles and 2,147 questions.
The repeat view reproduced all 84 recorded transitions across 12 reading pairs.
This check did not test dependency installation on a clean machine.
Historical studies retain their own contracts, manifests, aggregate outputs and
acceptance evidence. Provider execution and human-alignment results require their
separate named evidence. Private manuscripts and raw model responses are not
distributed.

HBQ-RS remains Apache-2.0. New original CWR application content uses the
CWR Community License: free commercial use and resale below US $10 million
in consolidated annual gross revenue, with separately negotiated permission
for larger company groups. Earlier Apache grants remain valid. See
[LICENSE](LICENSE), [licensing scope](docs/LICENSING.md), and [NOTICE](NOTICE).
Optional donations and their safety notes are documented in
[docs/DONATIONS.md](docs/DONATIONS.md).

### Local fixed-form checks

`cwr check-form --form villanelle --convention traditional_exact_full_line_refrains_v1 stanzas.json` checks stanza sizes and literal refrain positions; use `--form sestina --convention traditional_literal_end_words_sestets_only_v1` for the six-sestet end-word order. Input defaults to a JSON array of stanza arrays containing untrimmed verse-line strings; add `--text` for UTF-8 verse lines separated by single empty lines, or use `-` for standard input. Text accepts LF or CRLF and an optional BOM and final newline; it rejects blank leading, repeated or trailing stanza separators and surrounding whitespace rather than silently changing verse text. Layout and sequence are reported separately, with unsupported conventions, ambiguous anchors and unsupported end words unassessed. Villanelle mismatches show literal lines; sestina mismatches show lowercase end words without terminal punctuation, with locations to find the source lines. Exit codes are 0 for matches, 1 for a mismatch, 2 for invalid input, and 3 for an unassessed result. These opt-in factual checks do not assess rhyme, meter, envoi-word placement, alternative conventions or literary quality, and do not change rubric scores or gate verdicts. [Controlled diagnostic](evaluation-results/fixed-form-structural-gates-20261217/README.md).
