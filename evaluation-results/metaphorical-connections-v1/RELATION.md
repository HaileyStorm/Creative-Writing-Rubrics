# Does knowing one side of the metaphor help recover the other?

Development only. The [first study](README.md) exposed these labels.
A preliminary recount found 57 unanimous success/failure pairs matching
both exact noun counts (38 without either noun, 19 with at least one).
Visible recovery got 34 right versus 28 hidden; length got 31 plus one
tie. No new model prediction or choice of threshold from its results
before this follow-up. Preserve all four reserved prompts.

Keep the original poem intact. Before the original masked theme probe,
add "The image is Y." with the assigned image noun. For the reverse
direction supply "The theme is X." before the image probe. As before,
subtract each probe's score without the poem. Then subtract the
corresponding previously frozen visible gain without the added cue.
Average both differences. A positive score means the poem increased
the benefit of supplying the counterpart, relative to the same probe
without the poem. Higher predicts success. This interaction can also
reflect syntax, recency or redundancy; it cannot prove comprehension.
Use the same local model, casing, masks and six-decimal gain rounding.

Compare only within the original six development prompts. Primary:
match exact whole-word, case-insensitive mention counts separately for
each noun. Secondary: neither noun mentioned, some mentions matched
exactly, same presence regardless of count, and unrestricted. Use
unanimous success versus failure as before, excluding three divided
votes and one missing label. Report item and prompt support, tied
references, equal-prompt half-tie credit, paired prompt resamples and
omission ranges as before. Compare with visible and hidden minima, length,
constant, distinct nouns, and mean cued gain without subtracting uncued
gains. Show directional reversals and ties between the two cue directions.
They are context changes, not repeated judgments.

Require at least .65 primary credit, a .03 lead over all controls, a
positive lower paired limit against visible recovery and length, and
above .50 in both mention strata to justify broader development. No
automatic reserve use. No text or row-level outcomes published.
