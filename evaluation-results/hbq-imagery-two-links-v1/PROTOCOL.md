# Does a vivid detail answer the question, motivate the ending, or both?

The [moth example](../hbq-imagery-increment-v1/README.md) exposed a
problem with treating an image as incidental just because it does not
answer a question. It may explain the speaker's final action. Test
whether separating those jobs retains the alternative reading without
giving credit for unsupported links.

## Design

Two original AI-authored settings, each crossing two questions, two
images and two final actions. For each fixed image there are four
conditions: both links, question only, action only and neither. Matching
indices in [design.py](design.py) indicate an intended connection.
For instance steam can indicate boiling even if the speaker winds a
mobile; it can also motivate pouring water over coffee even if the
speaker asks about the baby. An alternative interpretation is possible.
These are design hypotheses, not human ratings or literary quality labels.

Compare the previous feature prompt (bridge) with two separate checks
(two). Both see the whole poem. The latter asks the judge to mentally
set one end aside, not a test of actually hiding lines. Keep the same
sensory precision scale. Define overall role for two as the larger link
score: one link suffices. This gives the new method two chances to
assign a high score. Also check false positives when neither link fits.

## Before results

For each of four images, on each reading, classify a connection as
supported at 2–3 and unsupported at 0–1. Score an image as a success
only when all four contexts are correct on **both** readings.

- Overall role: supported in both and either single-link context,
  unsupported in neither. Apply to both methods.
- Attribution: both individual checks match the intended pattern in
  every context. Only the new method claims to identify both links.
- Compare each single-link context against neither, requiring a
  strictly higher overall role. Report stable wins, losses, ties on
  both passes, ties on one and reversals across these eight contrasts.
  For each separate check also compare matching versus mismatching
  with the other end fixed at each level. Count unintended threshold
  changes when varying only the other end.

Advance the two-check prompt for more testing only if it achieves
attribution on at least three images across both settings, improves
overall success by at least one image over bridge, and rejects all four
neither contexts twice. Report each setting separately and the success
difference omitting each image. No selection on individual contrasts.
Length ties throughout. Always predicting a role succeeds on 12 of 16
texts but zero complete images. Constant vividness cannot establish
sensory discrimination. Report endpoint counts, exact repeats and
absolute drift for each score, including derived role.

Two passes in identical prompt-hash order, one poem and method per
fresh session, 64 serial current-account Sol/high attempts, tools off,
no sampler overrides. No replacement, retry or analysis of partial
results. Require distinct receipts, exact prompts and third-line quotes,
valid schemas and complete provenance before analysis. Keep native
records and reasons private. No human validation, independence across
variants, general poetry claim or change to CWR defaults.
