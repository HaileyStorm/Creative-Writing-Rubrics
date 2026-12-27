# Did linking the events explicitly improve decisions in longer prose?

**No observed gain. Stop advancing this instruction alone.** The general
and linked prompts both got the verdict and both passages right in
all 96 readings combined. Each passed all six conditions in the print
shop and all six on the winter survey. The gap for verdicts, evidence
and joint success was zero overall and zero leaving either story out.
The [screen](PROTOCOL.md) required a verdict advantage in each story.

| Prompt | Correct before / after / uncertain conditions | Same verdict on repeat | Same verdict after swap | Same evidence on repeat / swap |
|---|---:|---:|---:|---:|
| General | 4 / 4 / 4 | 24/24 | 24/24 | 24/24 / 24/24 |
| Linked | 4 / 4 / 4 | 24/24 | 24/24 | 24/24 / 24/24 |

Each condition required two readings in both orders. For example, Len
ordered breakfast for a refuge at 23:54 on December 11. He learned
where the children would stay at 23:49, at 00:01 the next day, or
somewhere in a window spanning both times. Both prompts distinguished
consistent knowledge, a contradiction and insufficient timing evidence.
Both had to cite two paragraphs, eliminating the [previous difference
over blank citations](../hbq-knowledge-transfer-v1/README.md).

On the 16 dated presentations per prompt, both readings had eight NO
and eight YES answers, zero missing binary scores and zero absolute
drift. All eight consistent versus contradictory contrasts kept their
intended order twice, with no ties or reversals. Each prompt correctly
abstained on the other eight presentations twice. A constant verdict
or assuming the first displayed event came first got 8/24 right.
Searching for the first literal occurrences of first and knew found
0/24 complete pairs of citations.

The two original stories run 1,065–1,110 words across variants with
577–741 intervening words. The 48 prompts cover 22 distinct texts:
two questions share one unchanged version per story. The prompts name
the fact and ask about timing. This ceiling does not show that a judge
can discover the problem unaided or maintain continuity across chapters.
There are no human outcomes and no change to rubric defaults.

## Replay

[Design](design.py) frozen at b6aa47f. All 96 first attempts completed
in distinct recorded Sol/high sessions. Local receipt replay and a
separate reconstruction of story order, source hashes, responses and
transitions matched. Run `python -B analyze.py results.json` here to
reproduce the [aggregate](aggregate.json) from the [public projection](results.json).
The analysis uses the original knowledge-order study in the same source tree.
