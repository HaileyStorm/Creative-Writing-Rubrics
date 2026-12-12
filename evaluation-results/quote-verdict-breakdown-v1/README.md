# Exact quotations in saved repeatability verdicts

This post-hoc breakdown uses the public five-repeat, one-story batching study in the adjacent `the-part-that-arrives-first-repeatability` directory. The published study already reports quotation-level exact-match rates; here the unit is a saved verdict record. A record is counted as having an exact quotation if at least one nonempty quoted string occurs literally in the published source.

| Arm | YES or NO verdict records | With no exact quotation | With at least one exact quotation |
| --- | ---: | ---: | ---: |
| 24 criteria per batch | 785 | 247 | 538 |
| One batch | 779 | 196 | 583 |

All of these YES/NO records contained at least one quotation; the table separates whether any matched exactly. The analysis reproduces the study's published quotation totals: 758/1,183 and 794/1,118, respectively, across all verdict states. The [aggregate](aggregate.json) also shows `CANNOT_ASSESS` and `NOT_APPLICABLE` records and binds the original ten verdict files.

Exact matching is a mechanical check, not an assessment that the quotation is relevant or supports the verdict. Nonmatches include possible paraphrases, ellipses, encoding differences or references to other context; they are not automatically fabricated. These counts include supplemental and penalty criteria and are not weighted score contributions. Repeated verdicts share the same story and criteria, so they are not independent examples. This is a post-hoc description of saved public outputs, not a causal batching estimate, model-wide error rate, native attestation or human validation.

From the repository root, reproduce with `python evaluation-results/quote-verdict-breakdown-v1/analyze.py > result.json`. The script checks the published source and verdict hashes and reconciles its quote totals with the earlier report; it makes no provider calls.
