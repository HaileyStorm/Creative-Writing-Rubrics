# Can sensory strength resolve tied imagery judgments?

Freeze before projecting this feature on the opened 41-poem panel.
Earlier results, including the direct-plus-length comparison and
[simile strength result](../hauser-simile-quality-v1/README.md), are
known. No new labels or grades. The transfer is from new word types
in a rewrite to all eligible types in a poem, not identical tasks.

Use the same six Lancaster perceptual means averaged equally over
distinct matched types, folding case and apostrophes, excluding like
and as as in the simile test. Use exact rational means. Exclude poems
without matches and poems without reader ratings from all comparisons.
Do not tune thresholds, directions or weights.

On each saved reading separately rank by graded imagery, then higher
strength only on exact grade ties. Compare with unmodified grade,
grade then more words, standalone strength and word count. Repeat
for direct vividness as a secondary comparison. Include CWR as a
reference. Repeat on equal-word pairs. Report rank credit on strict
reader means, half for ties. For repeated judgments report correct
and incorrect twice, flips and ties; net is (correct twice minus
incorrect twice) / all strict pairs. Remove the contribution of
fixed tie-breaks on pairs tied on both readings before attributing a
net improvement to changing judgments. No independent repeat claims
for a deterministic rule.

Use 4,000 paired reader and poem draws as in repeat_metrics.py. Report
paired differences, with undefined draws excluded and counted.
Consider further testing only if graded then strength improves credit
by ≥.02 on both passes over grade alone, matches or beats grade then
length on both, and has positive net gain after removing fixed ties.
No automatic adoption, confirmation or reserve use.
