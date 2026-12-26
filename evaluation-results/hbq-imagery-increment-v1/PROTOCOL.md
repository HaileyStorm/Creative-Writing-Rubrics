# Does the line add anything?

Synthetic mechanism screen only, after the [same-object test](../hbq-imagery-feature-v1/README.md).
Compare its feature-to-inference prompt (bridge) with an inventory of
what the other lines already establish (increment). The latter changes
the vividness target from absolute precision to sensory gain. It cannot
stand in for a whole-poem vividness grade.

In each of two poems substitute one of four third lines: long clue,
restatement, incidental sensation (nine words each), or short clue
(four words). These are design intentions, not reader judgments. The
last line can suggest an answer without supplying the sensory evidence.
A moth could also suggest darkness; a repeated image can carry emphasis.

For each arm and poem require these strict distinctions on **both** passes:

- On sensory score, long clue and incidental sensation each beat restatement.
- On role, long and short clues each beat both restatement and incidental sensation.

Count these 12 contrasts per arm as stable intended, stable opposite,
twice tied, once tied or reversed. Also report endpoint counts, drift
and short versus long clue role gaps. Advance increment to broader
development only if it passes all 12 and beats bridge on stable intended
count. No inference across populations, no tuning or scoring change.
Word count ties the equal lengths and ranks the short clue below both
controls. The sensory comparison deliberately does not penalize an
unrelated but perceptible detail.

Freeze prompts and order in [design.py](design.py). Two passes in the
same hash order, independent fresh sessions, 32 serial current-account
Sol/high calls with tools off, no sampling overrides. One poem and one
arm per request, no cross-condition context. Stop on any failure, no
resend or replacement. Require all receipts verified, distinct sessions,
matched repeated prompts, schema and exact line quotes before analysis.
Publish only public synthetic inputs and score projections.
