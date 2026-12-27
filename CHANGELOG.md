# Changelog

## 1.4.22 — 2026-12-27

- Compare the passages behind unanimous YES judgments with `--strength-passages` in the editorial report. Later locations appear without copying later notes or quotes. HBQ-RS 1.2.1 scoring is unchanged.
- On 41 poems, 114 of 231 repeated YES judgments shared the same set of located passages. In 54 comparisons at least one reading lacked a usable location.
- Expand the repeat comparison to 155 rows. The voice prompt followed the original in all six equal-word edit families. This synthetic result warrants further testing; it does not establish reader preference.

## 1.4.21 — 2026-12-27

- Set `missing_bounds=True` on either repeat comparison helper to bound the stable margin over all strict reference pairs, including those with missing grades. Complete-pair results and HBQ-RS 1.2.1 scoring stay unchanged.
- Expand the repeat comparison to 151 rows. Both knowledge prompts passed all 12 longer-prose conditions; explicitly linking the passages showed no advantage.
- Report imagery reconstruction limits. Direct vividness and two verdicts could recover at most 54 of 82 separate grades. Breaking ties by word surprise increased reversals and lowered reader agreement. Neither shortcut is recommended.

## 1.4.20 — 2026-12-26

- Compare repeated verdicts by check with `compare_revision_verdicts`. The report separates repairs and new failures from persistent problems, disagreement and unavailable evidence. HBQ-RS 1.2.1 scoring is unchanged.
- On synthetic nonfiction, both direct ratings and the share of faithful lines recognized all eight partial repairs twice. The overall verdict correctly stayed NO. The line check did not beat direct.
- Expand the repeat comparison to 145 rows. In poetry, even the best retrospective ranking of the six observed verdict patterns fell short of direct vividness. No new criterion or weighting is promoted.

## 1.4.19 — 2026-12-26

- Pass `shared_readers=True` to either repeat comparison helper to compare each pair using only its shared readers. The report counts pairs by overlap and distinguishes missing references from ties.
- Use `compare_scope_verdicts` to trace whole-draft and chapter changes on questions assessed everywhere. HBQ-RS 1.2.1 scoring and default comparison behavior are unchanged.
- Expand the repeatability index to 99 rows. On 27 seven-word controls, separate sensory resolution reduced rating error but failed the ranking screen. The PsychDepth shorter-story comparison was sensitive to premise weighting. Neither study changes defaults.

## 1.4.18 — 2026-12-26

- Reject contradictory hard-gate summaries in both readiness checks. A saved `VALID` summary can no longer hide a failed or unresolved listed requirement and allow a draft to win an interval comparison. HBQ-RS 1.2.1 scoring is unchanged.
- Add replay checks for 82 poetry and 24 story readings. The repeated image-interaction projection fell short of direct vividness on the 41 poems.
- Separate yes/no reversals from assessment changes in the batching study. On eight revision drafts, requiring the same winner in both display orders missed gains compared with either single order. These are development findings, not new defaults.

## 1.4.17 — 2026-12-26

- Check whether a ranking can reverse when comparing drafts graded on different passes. Set `cross_readings=True` in either repeat comparison helper.
- Trace changes in improvement, voice and defect judgments across repeated and swapped readings with `reconcile_revision_orders(..., explain_changes=True)`.
- Publish matched imagery, metaphor, critique and revision comparisons. The new sensory and calibration candidates did not pass their screens. HBQ-RS 1.2.1 scoring is unchanged.

## 1.4.16 — 2026-12-26

- Explain how deductions affected a saved score with `--explain-deductions`. Distinguish scores clipped to zero from unobserved scores and zeros that could be due to rounding.
- Add `chapter_difference_bounds` for an explicit roster of corresponding chapters. Reject misleading scores, bounds and status labels in standalone chapter charts.
- Add an optional `baseline` to `compare_repeat_methods` to track repeated errors corrected, retained or turned into ties.
- Report matched HANNA, imagery, PsychDepth and revision comparisons. On 80 generated HANNA stories, proportional deductions removed all 64 zeros but added nine shared correct rankings and nine shared mistakes. HBQ-RS 1.2.1 scoring is unchanged.

## 1.4.15 — 2026-12-26

- With `--shared-passages --artifact FILE`, group distinct NO judgments citing identical byte spans within a reading. Text and JSON show which questions share evidence. HBQ-RS 1.2.1 scoring is unchanged.
- Expand the source comparison to 95 repeatability rows. Separate repeated judgments from deterministic tie resolution, and compare imagery rating errors and recorded workload with direct vividness.
- Report that capping repeated negative citations left story rankings unchanged and that reading the surrounding passage gave no consistent advantage for predicting metaphor gains.

## 1.4.14 — 2026-12-23

- Add `--shared-passages` to editorial findings with `--artifact`. Link criticism to overlapping YES citations on other questions in the same reading. Use links to inspect tradeoffs, not to veto edits.
- Show shared chapter coverage across drafts and distinguish missing results, unobserved scores and actual zeros.
- Report revision outcomes, PsychDepth label comparisons and failed sensory and source-fit tests. Breaking graded imagery ties by sensory strength increased reversals from 7 to 89 on 779 reader-ordered pairs. HBQ-RS 1.2.1 scoring is unchanged.

## 1.4.13 — 2026-12-23

- Add `compare_repeat_methods` to report available and shared coverage, reader agreement, ties, reversals and drift. Optional groups keep rankings within comparable sets.
- Compare poetry judgments with a single reader and a panel, and test whether repeating a judgment improves ranking accuracy at matched coverage. The gain over selecting first-pass score gaps was uncertain.
- Bound the effect of missing LAMP answers and check Italian metaphor source overlap. Neither alternative LAMP rule beat baseline repeat credit under any scorable completion. HBQ-RS 1.2.1 scoring is unchanged.

## 1.4.12 — 2026-12-23

- Add `compare_repeat_orders` to distinguish stable correct rankings from stable mistakes, with ties, missing references, drift and endpoint counts.
- Add `--conflict-evidence` to show both sides of YES/NO disagreements in repeated editorial findings. With `--artifact`, compare each YES citation set to the first NO's located passages.
- Expand the source comparison to 86 repeatability rows, including 60 with net stable reader agreement. Report shared errors across judges, novel-excerpt coverage limits and failed transfer to caption object grounding. HBQ-RS 1.2.1 scoring is unchanged.

## 1.4.11 — 2026-12-23

- Before long-form binary judging, check the map's draft and units, scoped task instructions and completion policy even if the saved context hashes agree. Extend saved context verification to individual units.
- Reject saved long-form reports that contradict their declared completion status before rendering or assessing readiness. Update the v4 producer pin.
- Report unfiltered visual lookup performance, the contribution of fixed word counts to repeated poetry rankings, and PsychDepth comparisons matched on strategy and length. HBQ-RS 1.2.1 scoring is unchanged.

## 1.4.10 — 2026-12-23

- Add `VisualAnchorLookup` to locate visual words in English sentences using a local copy of the Lancaster norms. Return every tied match with original offsets and report vocabulary coverage.
- Add `reconcile_revision_orders` to distinguish a preference between edits from consistent improvement over the original draft.
- Check manuscript identity, completion status and referenced scopes in the task contract during standalone long-form report assembly. Update the v4 producer pin. HBQ-RS 1.2.1 scoring is unchanged.
- Include 75 repeatability comparisons and evidence on visual localization, metaphor context and revision advice in the source archive. Neither the metaphor checklist nor the revision filter passed its screen.

## 1.4.9 — 2026-12-23

- Reject mismatched drafts, maps and chapter selections during report assembly. Only the opening unit can be excluded as front matter. The v4 verifier pins the updated producer; HBQ-RS 1.2.1 scoring is unchanged.
- Show sampled versus eligible unit counts on every HTML scorecard with sampled results. Score bounds do not cover omitted chapters. Resume preserves verified earlier exports.
- Expand the source distribution to 69 repeatability comparisons. Report how chapter selection changed a draft comparison and how repeated imagery judgments compared with 51 individual readers. Neither result supports changing scoring defaults.

## 1.4.8 — 2026-12-23

- Label provisional chapters and show bounds for unobserved scores in local SVG charts. Resume recognizes an unchanged older chart without rewriting it.
- Add opt-in `--segmentation-version 10` for numbered volume headings followed by a new first chapter. Version 6 remains the default. HBQ-RS 1.2.1 scoring is unchanged.
- Expand the source distribution's repeat comparison from 57 to 65 rows. A new imagery prompt improved one literal inference on synthetic poems. The earlier confidence advantage on conflicting reader rankings did not transfer to a second source.

## 1.4.7 — 2026-12-23

- Add `reconcile_repeated_orders` to distinguish consistent edit choices, display-position reversals, ties and incomplete pairs across two readings in each order. HBQ-RS 1.2.1 scoring is unchanged.
- Report 48 blinded comparisons of the twelve development drafts and their edits. On the eight clean drafts CWR and generic feedback each won consistently three times, with two mixed outcomes.
- Expand the source archive's repeat comparison to 57 rows. Graded imagery retained fewer strict orders than direct vividness. On the later HANNA cohort, two focused depth scores gained credit only by tying more pairs.

## 1.4.6 — 2026-12-23

- Add `--require-matching-weight-audit` to saved-score comparisons. It can detect adjustments that round to identical displayed question weights. The optional check requires usable audits on both sides. Historical rankings and HBQ-RS 1.2.1 scoring defaults are unchanged.
- Report three-cycle comparisons for synthetic stories, segments and poems, bounds on repeated assessed judgments in QPC24, and limits of six-question applicability changes on PsychDepth. The imagery reader comparison did not establish a reliable reader-specific advantage.

## 1.4.5 — 2026-12-23

- Reject conflicting control and score labels in long-form reports and saved readiness. A score marked `SCORED` must have an observation. Historical reports without a status label remain readable.
- Update the v4 hierarchy verifier's producer hash for the reporting change. Scoring and the HBQ-RS 1.2.1 rubric are unchanged.
- Add the Fresh96 ranking and receipt checks, TTCW coverage bounds and HANNA shared-reader comparison to the source archive. The Fresh96 error reductions did not establish a ranking advantage.

## 1.4.4 — 2026-12-23

- Compare the actual passages behind repeated NO judgments when both `--repeat-evidence` and `--artifact` are supplied. Context-only quotations cannot establish matching passages in the writing.
- Check fixed local plans before routing. Selecting every eligible unit now reports complete coverage. Historical resumes retain their original prompt. The v4 composite verifier pins this build's producer; HBQ-RS 1.2.1 scoring remains unchanged.
- Expand the source archive's repeat comparison to 47 rows with six matched LAMP comparisons. Neither the LAMP profiles nor the imagery tie-breaks establish a consistent advantage.

- The scoring-step analysis in 1.4.0–1.4.3 source archives used absolute scores instead of reader-relative errors in its bootstrap. Four intervals comparing confidence with direct vividness and the midpoint are superseded. Use `evaluation-results/hbq-poetry-confidence-scoring-step-20261221/aggregate-v2.json`. Point errors, ordering, individual-reader results and application scoring are unchanged.

## 1.4.3 — 2026-12-23

- Reject a chapter identified as the whole-work result and refuse to relabel explicitly mismatched evaluator output.
- Reconstruct custom composites before rendering or checking readiness. Missing positively weighted scores and stale composites now stop the report. For exact checks against original inputs, use the v4 hierarchical verifier. Historical v2 and v3 verifiers retain their original producer commitments.
- Include a reproducible repeatability comparison and matched long-form evidence in the source distribution. HBQ-RS remains at 1.2.1; scoring defaults are unchanged.

## 1.4.2 — 2026-12-23

- Show missing and unassessed repeat judgments even when the first reading passed the question. Separate unanimous criticism from YES/NO conflicts, incomplete comparisons and applicability changes. Each displayed question appears once. Single-reading reports, JSON states and scoring are unchanged.
- Report repeat stability alongside discrimination and reader agreement. Include evidence on imagery resolution, order-sensitive revision judgments and focused psychological-depth scores. These are development results; no candidate is promoted. HBQ-RS remains at 1.2.1.

## 1.4.1 — 2026-12-23

- Reject missing, duplicated or misordered local results presented as a complete chapter assessment. A whole-work view without local results no longer claims local coverage in Markdown.
- Reject an observed score outside its reported interval before displaying a threshold decision, scorecard or local chart. Bounds without an observation remain available.
- Add optional `--repeat-evidence` and `--locate-crlf` to the review view. Later criticisms can show their own evidence. Quotes recovered across Windows line endings are explicitly distinguished from literal matches.
- Report the limitations of voting across domains, scoring highlighted imagery, and comparing different representations of long works. HBQ-RS remains at 1.2.1. Neither score defaults nor historical admission rules change.

## 1.4.0 — 2026-12-23

- Compare existing matched readings with `python -m hbqrs.editorial_findings --repeat RUN VERDICTS`. The view distinguishes recurring NO judgments from changes and missing observations. It shows later criticisms even when the first run passed the question. It does not rescore the work.
- Preserve literal template markers in offline report and setup pages. Reject zero local weight for weakest-unit and tail-trim profiles, and reject nonfinite combined weights. Resume still recognizes the exact historical renders.
- Include the experimental direct poetry-vividness, story-coherence and repetition-pair helpers. These require a caller-supplied evaluator; none replaces a rubric score.
- Report matched reader and expert comparisons, including negative results. On 47 same-strategy PsychDepth pairs, overall CWR scored .506 against .621 for adapted PDS and .637 for length. A lexical imagery baseline passed two additional reader frames on the same ten poems but did not generalize consistently across sources.
- Document the six previously exposed MFA targets that invalidate the original confirmation split. The cross-form revision comparison also found that the only pair separated by a targeted criterion favored the other revision for overall quality and voice.
- Include citation and release notes in the wheel and source archive. Link packaged documentation to public evidence at a fixed revision. The private worklog remains excluded.
- HBQ-RS remains at 1.2.1. This application release does not promote a research candidate or establish general human alignment, revision benefit or full-program completion.

## 1.3.0 — 2026-11-02

- Added opt-in `strict_import_v1` admission for new normalized imports while preserving historical permissive replay and original verdicts.
- Added descriptive decision-readiness reports and interval comparisons; missing assessments and eligibility remain separate from canonical score semantics.
- Added opt-in uncertainty-preserving ladder scoring and Unicode-whitespace quote grounding with offsets into unchanged source text. Historical defaults and raw judgments remain unchanged.
- Published matched TTCW expert and Dryad/Kyoto reader comparisons, selected repeats, floor/ceiling distributions and a portable measurement matrix. Availability-selected cohorts, original scales and negative or uncertain findings remain explicit.
- Added the closed HF32 frozen-candidate human-reference pilot: 27 complete HBQ banks produced no candidate changes. The matched 19-work HBQ/TTCW14 comparisons and conditional sensitivity ranges do not support promotion or a general winner claim. Six failed request positions remain retained without resend.
- Published bounded cross-form, poetry, long-form saved-state and revision-utility diagnostics. Synthetic reviews do not supply human labels; historical qualification categories, failed attempts and missing observations remain retained.
- Retired routine unit/integration suites and broad verification runner lanes. Current local acceptance exercises the affected shipped command and inspects release artifacts when packaging changes; historical study obligations remain separately scoped.
- Bound packaged results-page evidence links to immutable public Git paths. Private worklogs, ownership records, credentials and research state remain outside release archives.
- Applied the CWR Community License to new original CWR application content, retaining earlier Apache grants and Apache-2.0 for HBQ-RS. Distribution metadata and packaged component licenses describe the mixed scope.
- HBQ-RS content and identity remain at 1.2.1. These application and evidence updates do not promote a candidate, claim general literary validity or complete the ongoing research program.

## 1.2.3 — 2026-08-26

- Published the work-in-progress QPC24 V9 full-book aggregate: both complete artifacts are `VALID`, all selected units were evaluated without sampling, and the aggregate makes no rubric, weight, or criterion-ownership change.
- Compacted synthesis-only structured input JSON for large full-book long-form runs while preserving route and map prompt bytes, strict local schema/reference validation, and per-pass prompt/config bindings. Codex `input_too_large` failures now settle as non-retryable. HBQ-RS rubric content, standard identity, stable IDs, ownership, weights, polarity, bundles, and generated registry remain at 1.2.1.

## 1.2.2 — 2026-08-25

- Added opt-in long-form terminal lifecycle sidecars and exact selected-bundle geometry disclosure for full-fidelity validation runs, and verified exact-once strict-AI placement across nested judge runs. HBQ-RS rubric content, standard identity, stable IDs, ownership, weights, polarity, bundles, and generated registry remain at 1.2.1; this release does not publish a full-book result.

## 1.2.1 — 2026-08-25

- Published the four independently reviewed wording repairs for recurrence/applicability, excerpt scope, figurative semantic hinges, and material-context line breaks without changing stable IDs, criterion ownership, weights, polarity, or total module influence.
- Added experimental exact-repeat and paired-comparison contracts with fresh-session replicate receipts, median/MAD/sample-SD/range summaries, AB/BA ordering, and explicit derived-reuse lineage; the imported repeatability result remains exploratory and does not promote a runtime default.
- Published the exact-head QPC24 aggregate: six complete 221-leaf passes (60 calls, 1,326 positions) show strong stable separation from the public control, limited author-original versus GPT-5.6 Pro rewrite separation, and no basis for a wording or weighting promotion.
- Published provider-free architecture, scope-ablation, full-book planning, and development-only DSPy results. Negative and harness-invalid results remain explicit; DSPy is not a runtime dependency.
- Added the long-form validation-and-repair journey and preserved predecessor, partial, and failed study packages as historical lineage.

## 1.2.0 — 2026-08-22

- Promoted the validated S1 recurrence/applicability, S2 excerpt-scope, and figurative semantic-hinge wording. Their module versions are now `3`, `2`, and `2`; HBQ-RS remains 1.2.0 with unchanged IDs, ownership, polarity, weights, bundle influence, and 278-module / 2,145-leaf / 85-bundle counts.
- Published the aggregate-only figurative control-first confirmation: 18/18 first-attempt contacts and 3/3 on each of six public synthetic cases, a formal pass eligible only for independent promotion review; no wording promotion.
- Published the aggregate-only v7 figurative hinge treatment result: a 6/6 diagnostic pass that opens only a fresh 18-contact control-first confirmation; no wording promotion.
- Published the aggregate-only v5 figurative hinge treatment result: a 7/8 positive-but-unstable signal with no wording promotion or follow-on confirmation.
- Unified the current public identity at HBQ-RS 1.2.0. The 1.0.0, 277-module, 2,139-leaf inventory remains historical provenance.
- Upstreamed the six-leaf, opt-in `modifier.style.authored_content_treatment_fidelity` module with stable IDs; the current registry is 278 modules, 2,145 leaves, and 85 bundles.
- Promoted the validated material-context wording for `form.poetry.free_verse.line_breaks`; its stable ID, criterion ownership, weight, severity, evidence policy, and module influence are unchanged.
- Published aggregate-only P1 discordance; S1 repetition, clean-N/A successor, four-state v2 no-result, and v6 transport/schema no-result; figurative Phase A, isolated-anchor pilot, and static DSPy boundary search; and S2 disjoint-holdout, semantic-boundary successor, and fresh v2 confirmation results; updated the validation-and-repair journey with their bounded conclusions.
- Published the aggregate-only S1 v9 pre-provider prompt-parity `NO_RESULT`: no dispatch or provider contact occurred, all twelve planned slots remain untouched, and no wording inference or follow-on is authorized.
- Published the aggregate-only S1 v10 four-state screen: all 12 first-attempt calls reached their expected state with grounded exact quotes, opening only one fresh disjoint holdout; no promotion or DSPy follow-on.
- Published the aggregate-only terminal S1 v2 holdout execution-v1 `NO_RESULT_PROMPT_BYTE_BINDING_FAILURE`: one accepted response was non-voting after a raw newline mismatch, eleven slots remained untouched, and no retry, promotion, or DSPy inference is authorized.
- Published the aggregate-only terminal S1 v3 four-carrier repeatability result: all twelve first attempts were accepted, but the expected-`NO` carrier split to one `NO` and two `YES` outcomes. Three of four carriers were stable, so the terminal disposition is `INVALID_POSTCONTACT_NO_RETRY`; no settlement, promotion, DSPy follow-on, retry, or resume is authorized.
- Published the aggregate-only S1 incidental-recurrence execution-v2 result: all three fresh first attempts returned grounded `NO` without retries, rejection, or normalization. Settlement opens only the next holdout gate; promotion remains pending final review.

## 1.1.0 — 2026-08-20

- Added hash-bound v2 score descendants with optional effective-leaf confidence diagnostics by rubric role; retained immutable v1 score parents and legacy domain-point `report.confidence` compatibility.
- Added strict task contracts that keep weighted author goals separate from objective binding requirements.
- Added `cwr longform` for deterministic segmentation, constrained route selection, mapping, complete-source scoring, complete scope-correct local diagnostics by default, explicit WIP handling and opt-in sampling, bounded parallel workers, resumable reports, and accessible SVG/HTML output.
- Added optional hierarchical score profiles, a manuscript-bound profile generator, and offline full-report and embeddable-scorecard output with disclosed custom weights.
- Added optional offline setup, weight, report, scorecard, and status pages. They are CLI-generated helpers with no server, telemetry, template editor, or theme system.
- Added multi-sample batch manifests for independent automatic routing, one-sample shared routing, and plan-first per-sample review.
- Added bundle and task-contract overrides for controlled draft comparisons, plus a selected-question diagnostic report that prevents partial bundle runs from producing composite scores.
- Added `applies_when` and source references to judge packets, plus task-contract support across compile, score, render, and judge commands.
- Reframed the Gray Blood comparison as two matched six-chapter evaluations with valid whole-work scores and complete scope-correct chapter diagnostics.
- Published a complete short story and a frozen five-run repeatability study comparing batched HBQ, single-batch HBQ, compact analytic, and holistic judging.
- Added typed judge evidence: source-exact quotations are verified against the supplied artifact or context, while non-verbatim support is labeled as a summary; historical verdict files remain readable.
- Added bounded automatic retries for rejected binary batches, with every rejected provider response preserved outside the accepted checkpoint chain.
- Added an optional, tool-disabled Grok Build CLI provider with strict envelope validation and explicit disclosure when the CLI cannot attest the requested reasoning effort.
- Added the optional Windows Nous tool-free bridge provider, restricted to the declared DeepSeek V4 Flash and V4 Pro fallback models at `max`; unattested provider reasoning requires an explicit provisional opt-in.
- Kept all stable registry, bundle, criterion, and question IDs unchanged.

## 1.0.0 — 2026-08-20

- Public extract of HBQ-RS 1.0.0: 277 modules, 2,139 binary leaves, 85 bundles.
- Deterministic compile/score library and `cwr` CLI (validate, compile, score, list, show, pack, export, render-judge).
- Resumable `cwr judge` runner for OpenAI-compatible endpoints and Codex CLI, with explicit remote-send disclosure and a strict response schema.
- Quote-free long-form case-study groundwork with score reports, state maps, and comparative synthesis from two private six-chapter drafts.
- Judge protocols plus generalized open-review families.
- Neutralized two-role display wording; stable module, question, bundle, and criterion IDs unchanged.
- Apache-2.0 license for this original synthesis. Bibliographic sources remain separately licensed.
