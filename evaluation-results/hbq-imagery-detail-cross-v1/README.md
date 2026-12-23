# Does imagery clarity separate from use when both vary?

[Design](design.py) · `python -B design.py` prints the frozen schedule hash
`a5413e418f0213e101d80eb30663285dcb8eb3e4f14417c61c56157474d805d6`.
Synthetic development only. The [earlier experiment](../hbq-imagery-context-cross-v1/README.md)
found a use effect but every clarity score hit the ceiling.

**Four of six objects passed; do not advance to transfer testing.**
The judge distinguished detailed from plain openings in all 24 comparisons
and never changed clarity when only the ending changed. Intended endings
beat swaps on use 20 times, tied four times and never lost. The clock and
pear tree failed the requirement that the contrast hold on both readings.

| Object | Plain opening: intended − swapped use, first / repeat | Detailed opening: first / repeat | Pass |
|---|---:|---:|---|
| Mirror | 2 / 2 | 2 / 2 | Yes |
| Clock | 0 / 0 | 1 / 0 | No |
| Pear tree | 2 / 2 | 0 / 2 | No |
| Clothesline | 2 / 2 | 2 / 2 | Yes |
| Pencil | 3 / 3 | 3 / 3 | Yes |
| Compass | 1 / 1 | 2 / 2 | Yes |

**What went wrong?** A swap can still work. In three readings the judge
treated the clock as a third presence whose glass could be covered,
leaving the siblings alone. That ending was written for the mirror.
On the first detailed pear-tree reading, the judge saw the hanging fruit
as parallel to the laundry and gave both endings 2: picking fruit used
the tree but did not require the pears' particular color or shape. These
are post-result interpretations of model explanations, not human labels
or proof of error. Dependence on the object and dependence on its
specific sensory properties are different tests.

| Contrast (0–3) | Higher / tied / lower | Mean difference | Range omitting one block |
|---|---:|---:|---:|
| Clarity: detailed − plain | 24 / 0 / 0 | +2.000 | +2 to +2 |
| Clarity: intended − swapped | 0 / 24 / 0 | 0 | 0 to 0 |
| Use: intended − swapped | 20 / 4 / 0 | +1.708 | +1.438 to +2.000 |
| Use: detailed − plain | 1 / 19 / 4 | −.125 | −.188 to −.063 |

Each row counts 12 paired comparisons twice. The large clarity contrast
is between two deliberately different styles: plain openings always got
1, detailed openings always got 3. It does not demonstrate fine resolution
among vivid images. The plain versions can also add relational cues
such as ownership or company; matching length does not isolate detail.

| Axis | Counts at 0 / 1 / 2 / 3, first → repeat | Unchanged / 24 | Mean absolute drift | Same strict order / reversed / tied twice / became tied / tie broken |
|---|---|---:|---:|---:|
| Clarity | 0 / 12 / 0 / 12 → 0 / 12 / 0 / 12 | 24 | 0 | 144 / 0 / 132 / 0 / 0 |
| Use | 2 / 6 / 4 / 12 → 2 / 7 / 1 / 14 | 21 | .125 | 158 / 0 / 83 / 30 / 5 |

All 48 sessions completed without retry. Local replay verified distinct
sessions, schedule, prompts, allocations and response bindings; it does
not authenticate the backend. Run `python -B analyze.py result.json` here
to reproduce the decision from [scores](result.json). A separate recount
verified all contrasts, omission means, drift and rank counts. The score
projection excludes private native records and explanations.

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
