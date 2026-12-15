# Prospective direct-first coherence tie-break: same-source follow-up

Question: when a direct judge gives two stories the same discrete coherence
rating, do the already collected seven CWR coherence judgments improve their
ordering against separate, previously unexamined human reference records?
This method was chosen after inspecting CoheSentia test, Plot-guided and Next
Chapter results. Its consistent small observed benefits are exploratory and
do not constitute independent validation.

Candidate is a **lexicographic pair** `(direct, cwr_confidence_projection)`:
compare direct scores first; only when they are exactly equal compare the
weighted CWR confidence projection. For each assessed YES criterion use its
reported confidence; for NO use one minus confidence. Weight by the exact
existing seven-leaf bundle weights, omitting N/A and cannot-assess, and divide
by the sum of assessed weights. An empty or invalid projection is missing,
not zero. This is an uncalibrated ranking heuristic using two separate model
calls. It cannot correct a strict direct-order error, and it should not be
represented as a single calibrated rating or as an actual one-leaf judge.

Source is the author-released CoheSentia `data/TrainData.json` at commit
`891891af4d38518df2f305fa20a12bc9e63fd2e3`, Git blob
`085829e31bb7cd2bdef7e96d9185099d94bafa82`, 791,749 bytes. The 49 test-split
stories and their labels were examined earlier. This selection uses only new
train-split records with source labels structurally skipped until after both
arms' receipt-verified predictions are frozen. It is a **same-source**
prospective follow-up sharing annotation protocols and potentially raters; it
is not source-independent confirmation and is not a model-training holdout.
The source's authors report at least two trained raters per story. The exact
human display of titles and aggregation of consensus labels remain uncertain;
both model arms receive the released title. Public examples and model or task
exposure are not fully mapped. The repository has no verified dataset license;
publish only aggregates and source attribution, retaining individual stories,
judgments and references locally.

Outcome-blind selection: select 32 distinct valid train records by SHA-256
order of `cwr-cohesentia-tiebreak-v1` + NUL + exact UTF-8 StoryID, without
using any annotation value or metadata derived from labels. Require nonempty
title and text and 20–250 whitespace words after the documented renderer
trimming; remove exact normalized-text duplicates within the source and exact
normalized matches to the already assessed 49 CoheSentia test inputs. Record
these exclusions, raw/presented text hashes, and additional bounded overlap
checks against prior used inputs where available. This does not rule out
semantic duplicates, paper examples, other historical attempts, shared
authors, raters or model pretraining. A source/identity/schema ambiguity
stops the selection rather than substituting labels or randomizing after the
fact.

For each selected story, use the frozen existing seven-question CWR diagnostic
and a separate direct judge returning a 1–5 integer coherence rating or null.
Both see the same title and story. The direct prompt must follow the released
holistic coherence construct and its scale, not ask for the human consensus.
Use current-account Sol/high, tools disabled, no paid fallback, one serial
attempt per arm; retain exact prompts, schema, native receipt, outcome and
no-resend state. Freeze all admitted predictions and missingness after joining
the original process and replaying receipts, before decoding the selected
records' `HolisticData` or `IncrementalData` values.

Primary reference is the author's released holistic consensus, not a newly
calculated or recruited label; use incremental consensus only as a secondary
construct. On common cases with direct, CWR and valid holistic reference,
compare each unordered human-strict pair. Give 1 to a matching order, 0.5 to a
tie and 0 to an opposing order; exclude and count human-reference ties. Report
planned and actual cases, all order/tie/error counts, mean credit and direct
tie-break partitions for candidate, direct, CWR projection, canonical CWR,
word count and direct-then-word-count. The latter controls for a trivial
tie-break and preserves the exact same direct strict orders. Report score
distributions, actual quote/assessment coverage and missingness; no pair is
an independent person. Use the same cases and pair denominator for every
method in the primary comparison.

Practical development screen, fixed before reading selected labels: at least
24/32 common cases and 100 human-strict pairs, with candidate-minus-direct
credit at least +0.02 and candidate no worse than direct-then-word-count.
Otherwise the screen fails or is insufficient. A 10,000-draw paired story
bootstrap with seed 20261215 resamples stories, excludes pairs of the same
original story and retains sampled multiplicity; report its conditional
percentile intervals for candidate minus both direct controls. It does not
measure reader or population uncertainty. Use secondary incremental labels,
reference ties, scale endpoints, and the number and direction of resolved
direct ties as diagnostics. Results do not establish general writing quality,
causality, calibrated probabilities, overall system improvement, or a
release; a passing screen warrants a separately sourced prospective test and
an honest comparison of the extra cost of obtaining both arms.
