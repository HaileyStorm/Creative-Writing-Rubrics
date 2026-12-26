# What does a new sensory detail contribute?

**Keep the feature prompt for research. Do not advance the incremental
prompt.** Across two invented poems the [earlier feature check](../hbq-imagery-feature-v1/README.md)
preserved all 12 intended distinctions on both readings. Asking what
the line added lowered ceilings but preserved only 10. Neither method
has demonstrated a gain with readers here.

| Prompt | Sensory wins twice | Role wins twice | Tied once / twice | Reversals | Wrong twice |
|---|---:|---:|---:|---:|---:|
| Feature (bridge) | 4/4 | 8/8 | 0 / 0 | 0 | 0 |
| Increment | 4/4 | 6/8 | 1 / 1 | 0 | 0 |
| Word count, fixed | 0/4 | 0/8 | 8 ties total | — | 4 wrong, one calculation |

Both prompts separated new sensations from restatements of equal
length every time. The stronger test of role was whether a four-word
clue could beat a nine-word line. The feature prompt gave “The fridge
starts humming.” the same maximum role score as a longer description
of its metallic rattle, above both longer controls. It likewise gave
both versions of the fox tracks turning east maximum role.

**One detail accounts for both misses.** The incremental prompt gave
the moth brushing a wrist 2 for role twice, tying the short fridge clue
both times and the long clue on repeat (3 → 2). Both saved explanations
suggested the encounter itself could motivate putting the matches away.
This is a plausible alternative to the intended reading. The moth does
not answer whether power is back, but could change the meaning of the
ending. Future tests should separate answering an explicit question from
supporting another reading of the poem. Keep the original comparisons.

| 0–3 scale, 8 lines per pass | Floor, first / repeat | Ceiling, first / repeat | Mean absolute drift |
|---|---:|---:|---:|
| Feature sensory precision | 0 / 0 | 4 / 5 | .125 |
| Increment sensory gain | 2 / 2 | 3 / 2 | .125 |
| Feature role | 0 / 0 | 4 / 4 | 0 |
| Increment role | 0 / 0 | 1 / 0 | .125 |

Near endpoints within 10% equal exact endpoints. Short minus long clue
role was zero throughout except −1 on the first incremental fridge reading.
Precision and gain are different targets; zero gain for a repeated detail
need not mean it is hard to picture.

## Evidence

[Protocol](PROTOCOL.md) and [schedule](design.py) frozen at e6dd56a.
All 32 first attempts completed in distinct current-account Sol/high
sessions. Each of 16 prompts appeared twice in the same order. Local
receipt replay and a separate raw recount agreed. Run `python -B analyze.py`
beside [results.json](results.json). Slots are zero-based reading, poem,
line variant in protocol order and prompt. The two poems share conditions,
and contrasts reuse lines. These counts cannot estimate population
uncertainty, order effects, other judges or human alignment.
