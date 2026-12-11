# Scope-watch states in a short-story development bank

A prior [structural audit](../hbq-full-leaf-structural-audit-v1/README.md) marked eight criteria in nine scope or polarity findings for empirical investigation. The selected criteria were determined from that audit and the short-story question membership before their saved states were counted. This retrospective scan covers 51 previously selected PsychDepth development cases, with one saved model verdict per criterion and case.

| Criterion | YES | NO | NOT_APPLICABLE | CANNOT_ASSESS |
| --- | ---: | ---: | ---: | ---: |
| Causal chain | 37 | 14 | 0 | 0 |
| Short-story ending | 43 | 8 | 0 | 0 |
| Short-story structure | 21 | 30 | 0 | 0 |
| Figurative-language fatigue | 37 | 14 | 0 | 0 |
| Lexical repetition | 6 | 45 | 0 | 0 |
| Long-range repetition | 0 | 0 | 51 | 0 |
| Syntactic repetition | 34 | 17 | 0 | 0 |
| Accidental truncation | 51 | 0 | 0 | 0 |

All criteria have positive pass polarity: NO on lexical repetition is a recorded failure of that question, not a direct measure of quality. Long-range repetition is specified for long-scope work, so nonapplication in short stories is not itself a defect. The high lexical-repetition NO count warrants investigating whether topic continuity, deliberate recurrence and intrusive repetition are distinguished; it does not show that any particular verdict is wrong. No rubric wording or weight is changed here.

These are dependent, previously exposed development data. The counts do not establish human agreement, error rates, source-text representativeness, correctness, repeatability or a provider identity. A bounded review of three preselected local cases found defensible but contestable repetition explanations; that subjective review is not human validation or a sample-wide error estimate.

`python project.py PRIVATE_AGGREGATE.json` checks the retained count artifact's SHA-256 `72eeaebaca6441084aeba0aba5f0c3e556eb2da202271f98ae35a141f7f585f6` and prints only the eight aggregate state distributions. The underlying local producer was `psychdepth_scope_audit_v1.py` SHA-256 `66217d15437fd10ffad265f9f274445c8f27fb550a4af05ef634aaf0a62fb747`; it bound the selected case index and audit, checked saved verdict and score hashes and question membership, then counted states. This public projector reproduces the aggregate only, not raw-verdict replay or native provenance. Its input, individual judgments, source texts and human ratings are not distributed.

## Retrospective scoring sensitivity

For the same 51 cases, a later post-hoc calculation changed only the lexical-repetition verdict to `NOT_APPLICABLE` in a temporary in-memory copy of each saved verdict bank. The pinned current scorer reproduced each saved baseline score and coverage before the counterfactual was calculated. The observed score changed for 44 cases, by an average of +0.1801 points (mean absolute change 0.2404, range -0.5357 to +0.3969 on the 100-point scale). All 51 remained scored.

Among 110 within-premise story pairs, no ranking reversed and no tie was created or resolved. Equal-premise agreement with five previously opened reader-reference composites, using half credit for ties, remained 0.5457. Pooled Spearman association with the reader mean was 0.0810 before and 0.0862 after exclusion; this small descriptive change uses dependent, selected cases.

This is not a correction to a saved verdict or a finding that the criterion was inapplicable. The other repetition questions are renormalized within their shared penalty cap, so the calculation does not simply subtract a fixed penalty. This comparison was chosen after examining these development results and does not establish correct judgments, causal effects, independent validation or a case for changing the rubric. The private source-bound analysis script has SHA-256 `66e0924540c7a8729fbaa731a1381a74bc290b5d6d6c54b3539a1ab7b54cc396`; its aggregate result has SHA-256 `7033f1996dfcfb51616fd970be53c8579d9e02c5a4ad8822bbf1b8fd1bdc90cd`. The original verdicts and private references are not distributed.
