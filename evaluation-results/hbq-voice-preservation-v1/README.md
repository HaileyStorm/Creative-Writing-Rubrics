# Did a more detailed voice instruction help?

**No.** Both prompts ranked the intended voice-preserving edit above
the altered one on both readings in 10/12 comparisons. Both missed the
same two contrasts in the sink poem. The paired gap was zero even after
omitting any one of the six families. The detailed instruction also
changed one verdict when the tracked line was paraphrased, versus none
for general. It failed the [frozen screen](PROTOCOL.md).

**Length is a serious confound.** Simply choosing the edit closest in
word count to its original gets 11 right and ties once. This was found
[after dispatch and before response analysis](../literary-style-reader-agreement-v1/README.md#can-cadence-distinguish-the-closer-style).
Whitespace and Unicode word counts agree on those totals; closest
character count gets nine right and three wrong. The judges evaluated
each edit separately; the length rule compares two edits. This does
not demonstrate that either judge used length. It shows why the
intended orders alone cannot establish voice sensitivity.

| Two passes | General | Contrast |
|---|---:|---:|
| Intended verdicts / 24, first → repeat | 20 → 20 | 22 → 21 |
| Lost / kept, first → repeat | 12 / 12 → 12 / 12 | 14 / 10 → 13 / 11 |
| Same verdict / 24 | 24 | 23 |
| Same main cue / 24 | 16 | 18 |
| Verdict changes on line paraphrase / 24 | 0 | 1 |
| Strict intended / opposite twice | 10 / 2 | 10 / 0 |
| Tied twice / once / strict reversals | 0 / 0 / 0 | 1 / 1 / 0 |

No unclear calls. Mean absolute binary drift was 0 and .042. Contrast
changed one lost to kept, turning a tie into the opposite order.
Five other contrast readings repeated the verdict but changed the cue.
The cue is a single category, not a justification or evidence span.

Both prompts got all variants right twice for the two stories, both
excerpts and the orchard poem. In the sink poem, the intended
preserving edit replaces much of the diction while keeping the line
pattern. General called it lost and called the relineated version kept,
citing diction throughout. Contrast initially called both versions lost.
A reader might reasonably hear the speaker differently. These are design
intentions for synthetic edits, not human labels.

Each prompt got 5/6 contrasts right twice with the tracked sentence
copied and 5/6 with it replaced. Both got 6/6 where word overlap favored
the intended order and 4/6 where it opposed it. Constant kept and
verbatim sentence presence tied all 12; word-set Jaccard got six right
and six wrong. Fixed controls supply no independent repeat readings.
No revision benefit or scoring change follows.

## Reproduction

[Design](design.py) frozen at 4401e1b. All 96 first attempts completed
in distinct recorded Sol/high sessions. Receipt replay and an independent
text, response and transition check matched. Run `python -B analyze.py
results.json` for the [aggregate](aggregate.json) from the [projected
responses](results.json), and `python -B length.py` for the supplemental
[length comparison](length.json). Neither requires private inputs.
