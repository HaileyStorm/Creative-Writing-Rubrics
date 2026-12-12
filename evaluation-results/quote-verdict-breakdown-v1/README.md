# Exact quotations in saved repeatability verdicts

This post-hoc breakdown uses the public five-repeat, one-story batching study in the adjacent `the-part-that-arrives-first-repeatability` directory. The published study already reports quotation-level exact-match rates; here the unit is a saved verdict record. A record is counted as having an exact quotation if at least one nonempty quoted string occurs literally in the published source.

| Arm | YES or NO verdict records | With no exact quotation | With at least one exact quotation |
| --- | ---: | ---: | ---: |
| 24 criteria per batch | 785 | 247 | 538 |
| One batch | 779 | 196 | 583 |

All of these YES/NO records contained at least one quotation; the table separates whether any matched exactly. The analysis reproduces the study's published quotation totals: 758/1,183 and 794/1,118, respectively, across all verdict states. The [aggregate](aggregate.json) also shows `CANNOT_ASSESS` and `NOT_APPLICABLE` records and binds the original ten verdict files.

Exact matching is a mechanical check, not an assessment that the quotation is relevant or supports the verdict. Nonmatches include possible paraphrases, ellipses, encoding differences or references to other context; they are not automatically fabricated. These counts include supplemental and penalty criteria and are not weighted score contributions. Repeated verdicts share the same story and criteria, so they are not independent examples. This is a post-hoc description of saved public outputs, not a causal batching estimate, model-wide error rate, native attestation or human validation.

From the repository root, reproduce with `python evaluation-results/quote-verdict-breakdown-v1/analyze.py > result.json`. The script checks the published source and verdict hashes and reconciles its quote totals with the earlier report; it makes no provider calls.

## A stricter hypothetical

The current runner's `invalid_exact_quote_to_summary_v1` policy can relabel a nonmatching purported quote as a summary and record that normalization. A summary is not an exact quotation, and its relevance is a separate question. The older study's saved `quote` fields use a different format; this is not a replay of its native admission.

As a sensitivity analysis, `sensitivity.py` changes each saved YES/NO verdict with no literal quotation in the published story to `CANNOT_ASSESS`, then runs the current deterministic scorer. It first reproduces the saved final score, coverage, status and gate status in every run. Under this hypothetical, all ten runs move from `SCORED` to `PROVISIONAL`: weighted coverage ranges from 0.6330 to 0.7914, compared with 0.9586 to 0.9805 before the change. The [run-level results](sensitivity.json) retain the inputs and bounds.

This deliberately strict scenario is **not a proposed default or evidence that the affected verdicts are incorrect**. It treats all nonmatching strings as insufficient, even when a paraphrase or another context could support the judgment. The result shows sensitivity of this particular incomplete-evidence scenario, not the effect of the current normalization policy, an estimate of hallucination, or a human-alignment comparison. Reproduce with `python evaluation-results/quote-verdict-breakdown-v1/sensitivity.py . > sensitivity.json`, using the input versions recorded in the output.

## Formatting sensitivity

For the YES/NO records with no exact quotation in the first table, collapsing runs of whitespace to a single space recovers at least one source match in **159 of 247** records in the 24-criterion arm and **83 of 196** in the one-batch arm. A further 12 and 7 records, respectively, have a match only after Unicode NFKC normalization and folding curly quotes and en/em dashes to straight punctuation. That leaves 76 and 106 records without a match under these comparisons. The [aggregate](format-sensitivity.json) also reports counts per quotation, which have a different denominator.

These are progressively relaxed string comparisons, not evidence adjudication. Whitespace collapsing can join paragraphs; Unicode and punctuation folding can alter distinctions. A recovered match is not an exact quotation and does not show relevance. A remaining nonmatch does not establish fabrication. The earlier strict hypothetical deliberately does not make these relaxations, so its provisional scores should not be interpreted as an estimate of unsupported judgments. Reproduce using `format_sensitivity.py` from this directory; the result records the Python Unicode database version.

Using the same saved outputs, `normalized_score_sensitivity.py` changes YES/NO records to `CANNOT_ASSESS` only when **none** of their quotations matches after the full whitespace, NFKC and punctuation folding above. It first reproduces each saved baseline. Under this second hypothetical, eight of ten runs become `PROVISIONAL` and two remain `SCORED`; coverage ranges from 0.7961 to 0.8935. The [run-level output](normalized-score-sensitivity.json) contains all ten outcomes and input hashes.

This is a different, still hypothetical rule, not current admission behavior or a test of semantic support. Normalization can conflate distinct text; remaining nonmatches may still be valid paraphrases or references to other context. Its difference from the earlier exact-only result shows that the provisional outcome is sensitive to the string-matching rule, not which rule is correct.
