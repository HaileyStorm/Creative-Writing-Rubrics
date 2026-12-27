# Who actually learned the fact?

**The linked prompt passed the [transfer screen](PROTOCOL.md), but
only one verdict distinguished it from general.** Of 12 conditions,
linked passed 12 and general nine. Each required the verdict and both
citation slots to be right on two readings in each of two orders.
Omitting each story in turn left a 22.2 to 33.3 percentage point gap
(25 points overall). These are four invented stories, not a population
sample or evidence of reader agreement.

| Prompt | Consistent / 4 | Contradictory / 4 | Missing / 4 | Same verdict on repeat / 24 | Same verdict across orders / 24 |
|---|---:|---:|---:|---:|---:|
| General | 4 | 3 | 2 | 23 | 23 |
| Linked | 4 | 4 | 4 | 24 | 24 |

Both prompts correctly abstained on **all 16 missing observations
each** and always cited the use. Linked left the unavailable citation
empty every time. General supplied another passage seven times: Sal
learned the door code rather than the safe combination (four), or Otis
heard about Rye at school rather than learning the order (three).
Neither cited the replacement witness. Those details can help explain
why the evidence falls short. Allowing another citation alongside the
use gives both prompts 4/4 on missing evidence and narrows the overall
result to **12 versus 11**, as in the [earlier test](../hbq-knowledge-order-v1/README.md).
The strict gap partly measures how the instructions handle empty slots.

The remaining difference: Inez knew the winning number at 8:50 but
first learned it at 9:05. When use appeared first, general abstained
once and flagged the contradiction on repeat. Both prompts always
located both dated passages. The literal first/knew search recovered
0/24 citation sets. Reading display order as chronology got 8/24
verdicts right.

| Dated texts only | NO first → repeat | YES first → repeat | Binary both times / 16 | Consistent ranked higher twice / 8 |
|---|---:|---:|---:|---:|
| General | 7 → 8 | 8 → 8 | 15 | 7 |
| Linked | 8 → 8 | 8 → 8 | 16 | 8 |

No matched binary score drifted. One general comparison lacked a
first-pass rank. No ties or reversals. Cited text agreed in 23/24
repeats and 23/24 swaps for general, 24/24 each for linked. The support
change involved Otis, separate from the verdict change.

Keep linked for further testing on longer passages. Neither prompt
changes the rubric. No human ratings or event notes entered the prompts.

## Reproduction

[Design](design.py) frozen at 13f9a34. All 96 first attempts completed
in distinct recorded Sol/high sessions. Local receipt replay and a
separate source, session and response recount matched. Run
`python -B analyze.py results.json` for the [aggregate](aggregate.json)
and `python -B witnesses.py results.json` for the supplemental
[fragment comparison](witnesses.json). The [projection](results.json)
contains only study and terminal hashes, slots, prompt hashes and answers.
