# Is it the object or the detail?

**The feature check passed the [frozen screen](PROTOCOL.md).** In
four contexts it gave the intended sensory detail a higher contribution
score on both readings, compared with one context for the removal prompt.
Both prompts reliably preferred detailed lines to plain ones on vividness.
The gain was in recognizing how a particular detail fit its context.

Each object stayed the same. A coat dripping onto tiles gives a clue
about rain; the smell of resin and needles points to a walk among pines.
Two rows of knife marks on a table suggest a tally; a concealed drawer
can undermine a claim that a family has stopped hiding things. The
[poems and prompts](design.py) were fixed before collection. All third
lines have nine words. A word-count comparison would always tie.

| Context | Intended detail | Removal gap, first / repeat | Feature gap, first / repeat |
|---|---|---:|---:|
| Rain | Dripping coat | 0 / 0 | +1 / +2 |
| Pines | Resin and needles | 0 / +1 | +2 / +2 |
| Keeping score | Knife notches | +1 / +1 | +1 / +2 |
| Hiding things | Secret drawer | 0 / 0 | +1 / +1 |

Gaps are intended minus crossed role scores on 0–3. Both prompts
gave every intended detail 3 on both readings. The feature check
distinguished the details by giving less credit to the crossed lines.
Neither method ever reversed a primary ranking. Removal tied twice
in two contexts and broke a tie in one. The feature check won 2/2
stable contrasts versus 0/2 on physical inference, and 2/2 versus
1/2 on the brother's claims. The latter may reward obvious verbal
associations such as *secret* and *hiding*.

## What repeated, and what did not?

| Arm, 12 poems × two readings | Unchanged / 12 | Mean / max absolute drift | Floor / ceiling out of 24 |
|---|---:|---:|---:|
| Removal, role | 11 | .083 / 1 | 0 / 13 |
| Feature check, role | 10 | .167 / 1 | 0 / 8 |
| Removal, vividness | 12 | 0 / 0 | 0 / 16 |
| Feature check, vividness | 12 | 0 / 0 | 0 / 16 |

Both prompts scored the eight detailed lines 3 for vividness and
the four plain lines 1 on both readings. This tests a broad contrast,
not resolution among vivid lines. Intended role exceeded plain role
in all four contexts on both readings. Removal's margins were +1
throughout; the feature check's were +1 for the coat and +2 for the
table. In the secondary view holding each detail fixed while changing
the context, the feature check preserved four intended wins versus one
for removal. This reuses the same judgments.

The judge sometimes found a different, defensible link. In the rain
poem, a lingering pine scent could counterpoint the walker's silence
without showing that it had rained. In the scorekeeping poem a hidden
drawer could echo the speaker withholding a response. Likewise, a
plain coat in its usual place could underscore how little the speaker
knows. The result does not show that every crossed detail is inert.

## Reproduction and limits

All 48 first attempts completed in distinct current-account Sol/high
sessions. The 24 second-pass prompts matched the first byte for byte.
Local receipt replay and a separate recount checked the projections.
Run `python -B design.py` to print the plan digest and
`python -B analyze.py` to regenerate the comparisons from
[projected scores](results.json). Slots are reading, block, context,
line and arm, starting at zero; line 2 is plain. Private receipts
and explanations are excluded.

Two invented blocks, one requested judge and fixed order give no
population interval or independent reader validation. Advance only
to broader testing. Neither the feature prompt nor its scores replace
canonical imagery scoring.
