# Did the character know too soon?

**Advance the linked instruction for further testing only.** It met the
[frozen screen](PROTOCOL.md) on 12/12 conditions versus 11/12 for
the general prompt. Both located the intended pair of fragments on
every reading. The difference was **one abstention**. Omitting one
family at a time gave a joint success gap of 0 to 11.1 percentage
points, compared with 8.3 points overall.

In the festival case Ida knows about the substituted soundtrack on
night three but first learns of it on night four. When the passage
about night three appeared first, the general judge flagged the
contradiction initially but abstained on repeat. It cited the same two
fragments both times. The linked prompt flagged the contradiction
in both orders twice. All other conditions, including all three in
each of the draw, painter and library families, passed for both prompts.

| Prompt | Consistent / 4 | Contradictory / 4 | Unknown / 4 | Same verdict on repeat / 24 | Same verdict after swap / 24 |
|---|---:|---:|---:|---:|---:|
| General | 4 | 3 | 4 | 23 | 23 |
| Linked | 4 | 4 | 4 | 24 | 24 |

Success requires both verdict and citations on two readings in each
order. The repeat and swap changes involve the same response. Each
arm correctly abstained on all 16 unknown observations and used all
96 citation slots. A supplemental [text comparison](support.py)
verified the same pair of passages in all 24 swaps per arm, separate
from agreement on the numbered positions. A search for “first” and
“knew” found the intended pair on 6/24 texts, all in the draw family.
Assuming the first event shown happened first classified 8/24 correctly.

| Known timing only | Floor NO, first → repeat | Ceiling YES, first → repeat | Matched binary texts / 16 | Correct order twice / 8 |
|---|---:|---:|---:|---:|
| General | 8 → 7 | 8 → 8 | 15 | 7 |
| Linked | 8 → 8 | 8 → 8 | 16 | 8 |

No matched binary score drifted. All 16 first-pass contrasts across
arms ranked the consistent version higher. On repeat 15 did and one
lacked a binary comparison. There were no ties or reversals.

## Scope and replay

Four invented sets of six fragments are not a long-context test. The
general instruction already found every proposed citation; the
[novella coverage problem](../hbq-longform-representation-supplement-v1/README.md#did-full-text-citations-reach-both-ends-of-the-dependency)
remains open. No expert or reader judgments. The next test needs
competing information sources, less explicit timing and a real gap in
the available evidence. Neither prompt changes the registry.

The [design](design.py) was frozen at 5b47201. All 96 first attempts
completed in distinct recorded Sol/high sessions. Local replay and a
separate source and response recount matched. Run `python -B analyze.py
results.json` for the [aggregate](aggregate.json) and `python -B support.py
results.json` for the [supplement](support.json). The [projection](results.json)
omits private execution records.
