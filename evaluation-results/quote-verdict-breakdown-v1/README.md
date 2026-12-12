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
