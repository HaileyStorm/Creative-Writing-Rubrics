# Did the character know too soon?

In a [retained novella comparison](../hbq-longform-representation-supplement-v1/README.md#did-full-text-citations-reach-both-ends-of-the-dependency)
only one of 15 individual rubric answers cited clues in both proposed
regions. Here test the mechanism on short, controlled fragments. This
cannot establish long-context performance, evidence quality in novels
or agreement with human readers.

## Design

Four original AI-authored cases, each with six fragments. Change the
time of first learning a fact to precede its use (YES), follow it (NO),
or leave their relationship unspecified (CANNOT_ASSESS). The latter
still contains both events. A statement that someone knows something
is not independent evidence for when they learned it. Swap the two
event fragments as a separate factor. Hold the four distractors fixed.
The two locators score as a set, independently of presentation order.

Use the literal registry knowledge question with a general request for
two passages versus a request to identify acquisition and use and
compare their times. Both prompts permit the same two fragment numbers,
with zero for absence. No ambiguity between numbering and event time.
This tests the instruction as a whole, not the effect of each phrase.
The [renderer](design.py) stores slots as reading, family, timing state,
presentation swap and arm. The index and design key never enter prompts.

## Decision before results

For each family and timing condition require all four verdicts (two
orders × two readings) to match the design state. Separately count all
four citation sets matching the proposed pair, and both conditions
together. The 12 timing conditions share four families. Advance linked
for wider testing only with at least 10/12 joint successes including
all four unknowns, strictly more joint successes than general, and no
decrease in verdict-only successes in any state. No scoring change.

Report both arms by state and family, all missing locators, category
counts including correct and unnecessary abstention, same-order repeat
and changed-order verdict and evidence transitions. Give the joint
success gap and range omitting each family. The 16 full timing contrasts
per arm (four families × two orders × two readings × one contrast)
compare consistent with contradictory versions. Per order count strict
intended, opposite, tie or unassessed on each reading, reversals and
persistent ties. Report binary endpoints and matched drift separately
from unknowns. No continuous score or human reference.

A fixed pair of positions can cover at most one of four families, and
a uniform random pair has hit probability 1/15 per reading. Also measure
a cheap lexical control: take the first fragment containing the whole
word “first” and the first containing “knew”, case-insensitive. Use zero
if absent. An order shortcut predicts YES when acquisition is displayed
first, NO otherwise. Correct citations alone may be trivial. The same
controller wrote the examples and expectations; counts are sensitivity
diagnostics, not estimates of general accuracy.

## Collection

96 serial current-account Sol/high first attempts. Same prompt-hash order
on both passes, one isolated session per prompt per pass, tools off and
no sampler overrides. Stop on failure or ambiguity, never repair or
resend. Verify all source, prompt, schema, session, output and capacity
commitments before analysis. Require distinct nonzero citations when
both supplied. No historical packet reuse, narrative transfer, human
labeling or reserve access.
