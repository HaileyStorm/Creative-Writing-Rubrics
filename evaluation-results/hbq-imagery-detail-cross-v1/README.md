# Does imagery clarity separate from use when both vary?

[Design](design.py) · `python -B design.py` prints the frozen schedule hash
`a5413e418f0213e101d80eb30663285dcb8eb3e4f14417c61c56157474d805d6`.
Synthetic development only. The [earlier experiment](../hbq-imagery-context-cross-v1/README.md)
found a use effect but every clarity score hit the ceiling.

## Before grading

Three new AI-written blocks have two objects each. Cross a plain or
detailed opening with an intended or swapped ending. Within each object
the openings have equal word counts. Both endings appear with both
objects and both detail levels. Slot = block, object, ending, detail,
pass (zero-based); intended means object and ending indices match.
The manipulations are design intentions, not independent quality labels.

Keep both 0–3 scales and the instruction unchanged. Each tools-off
GPT-6.1 Sol high session on the current account sees one poem, no key,
other version or previous score. Grade 24 poems twice in reverse sequences;
no replacement or retry. Stop on ambiguity. Require 48 distinct locally
verified sessions and complete prompt and response linkage to analyze.
No added sampler controls. Scores share a response and may interact.

**Decision.** For an object to pass, on each reading:

1. Detailed must beat plain on clarity under both endings.
2. Intended must beat swapped on use under both detail levels.
3. Changing only the ending must leave clarity unchanged at both levels.

Require at least five of six objects including every block to prioritize
transfer testing. Report each requirement separately, even if the joint
rule fails. A constant score on either axis cannot pass. Also report
changes in use with detail: adding a property could change the ending's
dependence on that property, so these changes are diagnostic, not vetoes.

Report mean paired gaps and omit-one-block ranges, ties and reversals,
score distributions, absolute drift and all 276 pair transitions by axis.
Three constructed blocks do not support population inference. Word counts
do not control syntax, lexical cues or naturalness. Neither outcome
establishes reader alignment or a basis for changing canonical scoring.
