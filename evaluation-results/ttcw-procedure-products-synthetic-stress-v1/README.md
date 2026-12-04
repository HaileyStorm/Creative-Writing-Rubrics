# A synthetic stress test of a TTCW procedure-products comparator

**Independent artifact and arithmetic audit passed; full semantic audit remains incomplete.**

The historical concise-evidence and procedure-products packages produced different decisions on a small synthetic panel, with more abstentions in the procedure-products package. The procedure-products candidate retained 93 of 117 historical YES judgments. Its same-arm repeat agreement was 86/98 versus 82/98 for the historical concise-evidence comparator, but the higher total included substantially more matching abstentions. These results establish neither improved literary judgment nor human alignment, and support no rubric promotion.

## Design and scope

The planned panel comprised four pairs of newly AI-written tiny fictional texts: eight story variants, two comparator arms and two repeats, for 32 responses and 448 story/test slots. The paired edits concerned explicit duration, figurative wording, sensory detail and presentation with headings. Observable textual cues were distinguished from uncertain literary judgments; there were no human ratings or gold YES/NO answers. These are synthetic challenge controls, not a representative sample of adult fiction.

Both arms used the same fourteen source TTCW questions and interpretive definitions. The historical arm requested concise observations and exact quotations. The candidate additionally requested bounded, nonexhaustive procedure products for eight tests, including selected devices, contextual assessments and sensory-status reporting. Inventory counts were not quality thresholds. This is a comparison between TTCW adaptations, not a test of the complete CWR scoring system.

Story payloads were matched across arms and repeats. Request order was fixed, with arm order reversed in the second repeat. Actual execution used a named single-user-envelope mapping rather than preserving the logical system/user roles. Background instructions were augmented and environment contexts differed. Prompts, schemas and surrounding formatting differed: historical observation/explanation fields allowed 1600 characters and quotations 500; candidate limits were 800 and 250, with additional product fields. An explicit equal output-token ceiling and complete instruction/tool inventory were not attested. Thus even common-field results compare whole packages, with context and capacity confounds; they do not isolate an inventory instruction's causal effect.

Collection requested and reported `gpt-6.1-sol` with high reasoning effort through the native Codex CLI route. These are recorded route/settings reports, not independent backend attestation. No private account identity is included here.

All 28 available responses passed the study's local admission checks. Structural acceptance and exact quotation anchoring do not establish entailment, literary correctness or human validity. A provider-facing schema amendment followed early execution failures; original local admission rules remained in force. Failures were retained rather than relabeled as successful samples. An independent read-only audit checked artifact bindings and recounted the completed outputs, reproducing the aggregate counts. It did not establish remote settlement, complete semantic correctness or human validity.

## Completion and missingness

There were 28 admitted responses out of 32 planned (87.5%), yielding 392 available slots out of 448. Four responses remained unavailable: two initial unsuccessful requests and their two identical planned repeats, which were withheld. Both arms therefore lack both repeats of one story variant. Seven of eight variants have complete arm/repeat coverage; the original denominators remain intact. Missing responses are neither NO nor CANNOT_ASSESS.

| Verdict state | Historical | Procedure-products candidate |
| --- | ---: | ---: |
| YES |117|105|
| NO |66|62|
| CANNOT_ASSESS |13|29|
| Missing |28|28|
| Planned slots per arm |224|224|

On planned denominators, YES fell from 117/224 (52.23%) to 105/224 (46.88%); assessed coverage (YES or NO) fell from 183/224 (81.70%) to 167/224 (74.55%). Among 196 available slots per arm, abstention was 13/196 (6.63%) and 29/196 (14.80%). These rates describe outputs, not accuracy.

## Matched arm transitions

The table includes 196 available matched story/repeat/test pairs. The other 28 planned pairs were missing on both sides, giving 224 planned pairs in total. Rows are historical decisions and columns are candidate decisions.

| Historical → candidate | YES | NO | CANNOT_ASSESS |
| --- | ---: | ---: | ---: |
| YES |93|6|18|
| NO |7|52|7|
| CANNOT_ASSESS |5|4|4|

Of 117 historical YES decisions, 93 remained YES (79.49%), 18 became abstentions and 6 became NO. Thus clean YES retention was not demonstrated. The historical decisions are not gold: neither these losses nor the 12 new candidate YES decisions establish correct or incorrect literary judgments. Restricting analysis to jointly assessed cells changes the denominator and cannot substitute for the full transition table.

## Same-arm repeat agreement

Each available story contributed fourteen comparisons between its two repeats. There were 112 planned repeat pairs per arm; 98 were available and 14 for the unavailable duration variant remained missing, never counted as agreement. An independent completed-output recount verified the repeat totals and decomposition. Agreement includes matching abstentions; it does not measure truth, explanation stability or human alignment.

| Available synthetic variant | Historical agreement | Candidate agreement |
| --- | ---: | ---: |
| Duration B |10/14|12/14|
| Figurative wording A |13/14|13/14|
| Figurative wording B |12/14|14/14|
| Sensory detail A |12/14|11/14|
| Sensory detail B |13/14|14/14|
| Presentation A |12/14|12/14|
| Presentation B |10/14|10/14|
| Total |82/98 (83.67%)|86/98 (87.76%)|

| Repeat-pair outcome | Historical | Candidate |
| --- | ---: | ---: |
| YES in both repeats |53|47|
| NO in both repeats |27|27|
| CANNOT_ASSESS in both repeats |2|12|
| Different verdicts |16|12|
| Available repeat pairs |98|98|

The candidate's four additional agreements coexist with ten additional matching abstentions and six fewer matching assessed verdicts. This decomposition prevents the overall total from being mistaken for stronger substantive agreement. It is descriptive and post hoc; no significance test or general reliability ranking is claimed. The fourteen tests share stories, variants share four families, and repeat contexts differ. These 98 pairs are not 98 independent observations. The unavailable variant contributes no repeatability result.

## Bounded agent review and interpretation

Separate post-hoc agent reviews inspected available matched outputs and repeats. They recorded cue recognition, possible coverage differences, judgment shifts and uncertain inferences. Some candidate cue-coverage gains were narrow or did not persist across repeats; omission was not treated as false denial. The reviews did not establish a factual-error repair or clean literary no-loss. Grounded quotations did not automatically validate the claims they accompanied.

The mechanical report did not classify semantic claims and has no complete atomic claim/cue audit. Its unknown semantic fields must not be read as zero factual errors or complete recognition. The separate narrative reviews are bounded agent interpretations, not human validation or a completed semantic census. The independent mechanical audit passed within its artifact/arithmetic scope.

An outcome-informed assessment proposed that the candidate may shift provisional reader judgment toward demands for proof of universal novelty or measured reader response. A later one-paragraph calibration alternative was prepared as an inactive hypothesis. Neither that mechanism nor the alternative is validated; the alternative was not part of this study. Lower abstention could also increase unsupported confidence. Any future comparison needs new frozen data and conditions, with genuine uncertainty, contradiction and omission kept distinct.

The observed panel is small, synthetic, incomplete and dependent. There is no expert or nonexpert human reference, population estimate, causal effect, complete native-tool attestation, or basis for promotion. The useful findings are the explicit retention/abstention tradeoff and the distinction between repeat agreement and substantive correctness.

## Reproduction and availability

The accompanying aggregate tables contain observed counts, not invented observations. Run `python -B recalculate.py` to verify table margins and reproduce the arithmetic and repeat-agreement decomposition using only aggregate-counts.json. No additional package is required. The script does not access the underlying study, private report, raw texts, prompts, instructions, outputs, receipts or user configuration. Those inputs are not distributed in this package, so this is arithmetic reproducibility from disclosed aggregates, not independent reproduction of collection, admission, source extraction or semantic review. Nothing in this package publishes or launches a study.
