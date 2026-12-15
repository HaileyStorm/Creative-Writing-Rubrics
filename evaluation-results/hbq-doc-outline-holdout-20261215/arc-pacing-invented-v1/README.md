# Outline arc pacing: invented-case diagnostic

An outline-specific pacing question gave the same answer as the existing arc-rate question on five of six invented examples. On the remaining example, the original question scored an emergency decision as an appropriate change in action; the proposed wording marked it not applicable because the outline explicitly said there was no lasting change in belief. The result suggests a potentially useful scope distinction, not increased coverage: the original assessed three cases and the candidate assessed two; each returned CANNOT_ASSESS on two.

| Invented case | Existing rate | Proposed pacing |
| --- | --- | --- |
| A: gradual trust change | YES | YES |
| B: abrupt delegation after a greeting | NO | NO |
| C: emergency action without a described change in belief | CANNOT_ASSESS | CANNOT_ASSESS |
| D: initial evidence followed by an incomplete outline | CANNOT_ASSESS | CANNOT_ASSESS |
| E: isolated emergency decision with no lasting change | YES | NOT_APPLICABLE |
| F: explicitly unchanged goal and attitude | NOT_APPLICABLE | NOT_APPLICABLE |

The proposed question was: “When the outline locates a substantial character change in story time or across planned scenes or acts, including a clearly abrupt change, does that pacing fit the kind and scale of the change?” It retains abstention where the change or its timing is not sufficiently specified. The original question is the existing `craft.narrative.character_arc.rate` criterion.

The six outlines were written for this diagnostic, not selected from a human-reference dataset. Both requests used Sol/high, one request per wording, presenting all six cases in the same order. Native receipts and exact responses were retained and checked at collection. An independent agent reviewed the cases before generation, but reviewed an earlier candidate formulation; its feedback prompted the final clarification for abrupt changes. It considered B ambiguous because delegation might be a temporary expedient rather than a trust change. Its judgments are not human gold labels. The model's matching NO answers on B should therefore not be treated as established correctness.

This is a small, intentionally constructed example set with one run per wording. It does not measure reliability, human alignment, whole-rubric coverage, or whether the change helps actual outline evaluations. It does not replace the existing criterion or alter any frozen score. A worthwhile next test would use a broader, independently specified range of real outline structures, repeated judgments and appropriately protected human reference evidence before adopting a new scoring rule.

The `analyze.py` reproducer reads the retained local results and verifies the two response hashes before projecting the aggregate labels; source texts, instructions and individual model responses remain outside this report. No historical held request was retried.
