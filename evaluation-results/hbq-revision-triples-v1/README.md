# Revision utility: comparing both edits with their original

[Separate issue-level follow-up](../hbq-revision-targets-v1/README.md):
both edits improved 13 of 31 proposed issues in both orders on the clean
drafts. That judge saw the suggestions; this comparison withheld them.

**No consistent advantage for CWR feedback.** Among the eight clean
drafts, three favored CWR on all four readings, three favored generic
feedback and two changed winners. Only two CWR and three generic edits
consistently improved on the original while preserving voice and avoiding
new defects. Winning against another edit is not the same as improving
the draft: CWR won two poems consistently, but none of its poem edits
was rated better than the original even once.

| Drafts | Consistent CWR / generic / mixed | Choices CWR / generic | Same winner on repeat | Same winner on swap | Useful drafts CWR / generic | Net CWR wins, worst to best |
|---|---:|---:|---:|---:|---:|---:|
| Stories (4) | 1 / 1 / 2 | 9 / 7 | 7/8 | 5/8 | 2 / 2 | −2 to +2 |
| Poems (4) | 2 / 2 / 0 | 8 / 8 | 8/8 | 8/8 | 0 / 1 | 0 to 0 |
| **Clean (8)** | **3 / 3 / 2** | **17 / 15** | **15/16** | **13/16** | **2 / 3** | **−2 to +2** |
| Excerpts, exception (4) | 2 / 2 / 0 | 8 / 8 | 8/8 | 8/8 | 3 / 2 | 0 to 0 |
| All (12) | 5 / 5 / 2 | 25 / 23 | 23/24 | 21/24 | 5 / 5 | −2 to +2 |

The three swap reversals were two first-slot wins in both orders and
one second-slot win in both. One fixed-order repeat reversed. All
reversals involved stories. No comparison tied or was unavailable.
The worst/best range assigns the mixed roots either way; it is not a
confidence interval. The clean and full summaries overlap the form rows.

| Drafts | CWR better / level / worse | Generic better / level / worse | New defect CWR / generic | Readings per arm |
|---|---:|---:|---:|---:|
| Stories | 8 / 7 / 1 | 10 / 3 / 3 | 1 / 3 | 16 |
| Poems | 0 / 12 / 4 | 7 / 1 / 8 | 4 / 1 | 16 |
| Clean | 8 / 19 / 5 | 17 / 4 / 11 | 5 / 4 | 32 |
| Excerpts, exception | 12 / 3 / 1 | 8 / 5 / 3 | 1 / 4 | 16 |
| All | 20 / 22 / 6 | 25 / 9 / 14 | 6 / 8 | 48 |

All 96 edit assessments said voice was kept. That measure did not
discriminate. All better ratings coincided with no new defect. The
judge can prefer a less damaging edit even if neither helped. Repeated
ratings are not additional drafts. This study measures one judge's
choices, not human utility or independent confirmation.

## Did the same edit help on every reading?

The preference between poem edits never switched, but the judgment
against the original changed for one generic poem edit. On r13 it was
better three times and level once. On r16 the generic edit was worse
all four times, yet only one reading identified a new defect.

| Form and feedback | Change agrees, fixed / swapped | Defect agrees, fixed / swapped |
|---|---:|---:|
| Story, CWR | 7/8 / 7/8 | 7/8 / 7/8 |
| Story, generic | 6/8 / 6/8 | 7/8 / 7/8 |
| Poem, CWR | 8/8 / 8/8 | 8/8 / 8/8 |
| Poem, generic | 7/8 / 7/8 | 7/8 / 7/8 |
| Excerpt exception, CWR | 7/8 / 7/8 | 7/8 / 7/8 |
| Excerpt exception, generic | 7/8 / 7/8 | 8/8 / 8/8 |

Each cell compares four edits twice. Fixed compares readings without
moving the edit; swapped compares positions within a reading. On r02
the generic story edit went from better to worse on repeat in second
position. Both first-position readings said worse. That single outlying
judgment contributes to both columns, so the two discrepancies do not
independently establish position bias. Voice always agreed because every
reading said kept. No additional grading or human reference.

Run [stability.py](stability.py) beside the published projection for
[all transitions](stability.json). A separate count keyed by displayed
position and reading reproduced every row of the [revision diagnostic](../../docs/benchmarking.md#did-the-assessment-change-on-repeat-or-when-the-edits-moved).

Local replay verified 48 distinct sessions, schedule and response
bindings. All 96 quotes matched the corresponding edit. Run
`python -B analyze.py result.json` here in the source tree to reproduce
the [projected judgments](result.json). An independent recount matched
the choices, repeat and swap dispositions, and edit outcomes. No local
check authenticates the backend.

## Would a second display order improve edit selection?

**No net improvement here.** Choosing the winner in just one order
produced 19 favorable assessments in the other round, whichever edit
appeared first. Requiring agreement across orders reduced that to 15.
It avoided two adverse assessments compared with showing CWR first,
but none compared with showing generic first.

This post-hoc analysis uses eight clean drafts. Select on round 1 and
check the chosen edit against the original in both orders of round 2,
then reverse rounds. A disagreement under the agreement rule keeps the
original. A gain requirement means both selection readings judged the
edit better, voice kept and no new defect. The single-arm gain rules
still use judgments made with both edits visible.

| Rule | CWR / generic / keep original (16 decisions) | Decision changed across rounds (of 8) | Better / level / adverse on selected edits | Net per assessment slot |
|---|---:|---:|---:|---:|
| Always CWR | 16 / 0 / 0 | 0 | 8 / 19 / 5 | .094 |
| Always generic | 0 / 16 / 0 | 0 | 17 / 4 / 11 | .188 |
| Winner, CWR shown first | 9 / 7 / 0 | 1 | 19 / 11 / 2 | .531 |
| Winner, generic shown first | 8 / 8 / 0 | 0 | 19 / 13 / 0 | .594 |
| Agreed winner | 7 / 6 / 3 | 1 | 15 / 11 / 0 | .469 |
| Agreed winner plus gain | 2 / 5 / 9 | 1 | 13 / 1 / 0 | .406 |
| CWR only with gain | 4 / 0 / 12 | 0 | 8 / 0 / 0 | .250 |
| Generic only with gain | 0 / 7 / 9 | 1 | 13 / 1 / 0 | .406 |

Net is (better minus adverse) / 32. Worse, voice loss or a new defect
counts once as adverse. Keeping the original scores zero by definition;
it is not an observed tie. The two fixed rules cannot switch. Averaging
the two single orders equally gives .5625, versus .46875 with agreement.
Dropping one draft at a time, agreement minus CWR-first ranged from
−.143 to +.071 and agreement minus generic-first from −.143 to 0.
All three decisions to keep the draft under agreement were stories
(r02 and r03). On poems, the two CWR winners (r14 and r16) were rated
level in all eight checks. The two generic winners had seven better
and one level. The four excerpt exceptions separately gave 16/16
better checks for the agreed winner.

Run `python -B selection.py` here for all strata and paired omission
ranges. Each round serves both roles in different comparisons. This
checks consistency with the same model's other sessions on already
examined drafts. The 32 slots are not independent cases; the ranges
are sensitivity checks, not confidence intervals. These results do not
justify a preferred order, automatic editing or a human benefit claim.

## Did both edits keep the same parts of the original?

**Every proposed passage survived verbatim in both edits.** The
[original generator](../cwr-ai-revision-utility-p5-v1/README.md)
identified passages worth keeping before feedback. Both critics saw
those proposals, had 180 words and could flag at most three issues.
Editors received the same original, context and revision limits, one
revision per arm. Equal hidden compute is unverified. The blind judges
did not receive the preservation notes.

| Drafts | Passages kept by both | Other wording kept, CWR / generic | CWR minus generic retention advantage [omit one draft] |
|---|---:|---:|---:|
| Stories | 15/15 | 91.1% / 92.6% | +1.5 pp [+0.1, +3.0] |
| Poems | 15/15 | 79.8% / 77.7% | −2.1 pp [−7.1, +0.5] |
| Clean | 30/30 | 85.5% / 85.2% | −0.3 pp [−2.2, +1.1] |
| Excerpts, execution exception | 14/14 | 91.0% / 91.3% | +0.3 pp [−1.6, +1.5] |

For each anchor we measured how often other word sequences of the same
length survived anywhere in the edit, excluding windows touching any
anchor. Subtract this control rate from anchor retention and weight
drafts equally. Because both arms preserved every anchor, differences
in this advantage reflect only changes elsewhere. The overlapping windows
are not independent examples, and the generator chose the anchors.

On the eight clean drafts, **four of 16 edits drew a new-defect flag**
at least once despite keeping every passage. Only five improved on the
original without a voice or defect concern on all four readings. The
excerpt pairs separately had two flagged edits and five consistent gains
out of eight. No changed-anchor group exists. These data cannot show
whether the judge would notice a loss of voice or whether keeping a
passage caused an improvement. The six held-back drafts remain closed.

Run `python -B anchors.py` here for the [aggregate](anchors.json).
A separate character-offset recount matched all eight control rates,
literal retention and clean outcome counts. [Analysis plan](ANCHORS.md).

## Frozen development comparison

A separate follow-up to the [original study](../cwr-ai-revision-utility-p5-v1/README.md)
and [partial repeats](../hbq-revision-utility-later-cycles-v1/README.md).
All 12 published AI drafts and their 24 existing edits; no confirmation
texts. The eight stories and poems form the primary set. Keep all four
excerpts separate because their generic editor had a documented execution
exception. No completion of the historical two-endpoint design is implied.

[Prompt, schema and schedule](design.py): run `python -B design.py`;
plan SHA-256 `c6f1865115a60134db67eb5c8cc71a922637cad42c5079cca53397518485006f`.
Use the same original, brief, title and context, with the two unlabeled
edits shown in both orders twice. Use separate current-account GPT-6.1
Sol high sessions, tools off, no added sampler controls. One call per
slot; no retries or replacements. Require 48 distinct locally verified
sessions before analysis. Mark an edit assessment unsupported if its
nonempty quote isn't an exact substring of that edit. Exclude the whole
comparison from the primary endpoint if either quote fails or choice
is unclear. Report missingness and retain all attempts.

**Primary:** count roots where all four comparisons prefer the same
edit after decoding order. Split other roots into all ties, mixed and
incomplete. Also show all choice counts, agreement at fixed order across
repeats and after swapping order within each pass, separating strict
reversals from ties. One vote per root for a consistent preference;
show bounds assigning all unresolved roots to either side. No
population or promotion claim from eight clean roots.

For each edit report improvement, voice retention and new defect flags
relative to the original. Count a useful edit only if all four readings
find improvement, kept voice and no new defect. Show results by form,
clean subset and full set. Unclear fields cannot establish usefulness.
The prompt does not reveal target critiques; intended issue resolution
requires separate evidence. Quote matching checks location, not meaning.
All ratings come from one model family also involved in editing, with
the original always first. They cannot establish human preference.
