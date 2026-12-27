# Does the preferred edit change with the original voice?

**Advance the voice question for further testing only.** It followed both
originals in all six constructed families, versus four for character
trigrams and two for overall editing. The difference from overall was
+4/6, or +3/5 to +4/5 after dropping any one family. This passes the
[frozen rule](PROTOCOL.md). Six families cannot establish a population
effect or whether readers benefit.

Each of two stories, two excerpts and two poems has two versions of the
original and the same two possible edits. A family succeeds only if all
eight choices follow the designed pattern: both originals, both display
orders and two separate readings. The [earlier test](../hbq-voice-preservation-v1/README.md)
let closest length recover 11/12 contrasts. Here length and word overlap
tie on all 12 originals. Character trigrams match nine, tie twice and
miss one; cadence matches four and ties eight. These controls are
deterministic, not repeated judgments.

| Measure | Preserve voice | Edit overall |
|---|---:|---:|
| Match / other / tie / unavailable | 48 / 0 / 0 / 0 | 34 / 14 / 0 / 0 |
| First / second option chosen | 24 / 24 | 26 / 22 |
| Same edit on repeat / reversal | 24 / 0 | 22 / 2 |
| Mean absolute repeat drift (0–100) | 0 | 8.33 |
| Same edit after display swap / chose first twice | 24 / 0 | 22 / 2 |
| Changed edit with original / kept edit | 24 / 0 | 10 / 14 |
| Families always choosing one edit across originals | 0 | 2 |

Match scores saturate for voice. The reason to investigate further is
that changing just the original reversed the selected edit in every
comparison. In contrast, overall matched 17/24 on each pass but changed
two decisions in opposite directions. It always picked the same edit
within one story and one poem. That can be a valid editorial preference:
preserving the pattern is not necessarily the best revision. Meaning
may also change, and copying conspicuous arrangements may suffice.
[Reader style switches](../literary-style-reader-agreement-v1/README.md#does-a-different-reference-change-the-same-readers-choice)
are a separate human task, not validation of these edits.

Run `python analyze.py results.json` here to reproduce [the aggregate](aggregate.json)
from the [choices](results.json) and [design](design.py). In source_changes,
match→match means switching edits; match→other means retaining one.
All 96 first attempts used gpt-6.1-sol high in distinct sessions.
[Receipt checks](../linked-completed-census-v1/README.md) cover positions
6644–6739. No rubric defaults changed.
