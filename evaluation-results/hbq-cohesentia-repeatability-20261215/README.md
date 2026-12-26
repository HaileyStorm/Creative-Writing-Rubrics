# CoheSentia coherence: paired repeatability

On 12 intentionally selected stories, one repeat using the same requested model and prompts reproduced **77 of 84 criterion states**. Among the 66 story pairs, the canonical score retained the same strict order for 44, tied both times for 15 and changed from a strict order to a tie for seven. No strict pair reversed. The direct coherence rating reversed one pair, and the confidence projection reversed two. Pair observations share stories and are not independent.

| Method | Mean / maximum absolute score change | Same strict order | Tied both | Strict to tie | Tie to strict | Reversed | Exact ceiling, first / repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Canonical CWR, 0–100 | 4.00 / 14.55 | 44 | 15 | 7 | 0 | 0 | 6 / 7 |
| Confidence projection, 0–1 | 0.0360 / 0.1066 | 61 | 3 | 0 | 0 | 2 | 0 / 0 |
| Direct coherence, 0–100 | 1.33 / 5 | 63 | 0 | 1 | 1 | 1 | 0 / 1 |

Near-ceiling counts (the upper inclusive 10% of each range) were 6/7 canonical, 5/6 confidence and 5/5 direct, first/repeat. Each method covers all 12 cases and all 66 unordered pairs. The confidence projection is computed from the same seven CWR judgments; its confidence is not known to be calibrated. Its 0–1 changes cannot be compared directly to 0–100 changes.

This sample deliberately included six prior maximum-score cases and six below maximum, selected after the earlier results were known. All 42 leaf states in the first stratum repeated, versus 35 of 42 in the second; mean canonical changes were 0 and 8.00 points respectively. These are conditional, small-sample descriptions, not population rates. The previous human results were not used here as new validation, and repeated model judgments are neither independent human judgments nor inter-model reliability.

## Alignment on the repeated subset

A post-hoc comparison uses the **same trained-rater holistic means** and both saved passes for these 12 stories. Of 66 pairs, 21 reference ties are excluded. On the remaining 45, agreement/tie/opposition counts were:

| Method | First pass | Repeat |
| --- | ---: | ---: |
| Canonical CWR | 30 / 9 / 6 (credit 23/30) | 30 / 11 / 4 (71/90) |
| Confidence projection | 39 / 0 / 6 (13/15) | 40 / 0 / 5 (8/9) |
| Direct judge | 39 / 0 / 6 (13/15) | 38 / 0 / 7 (38/45) |

Agreement receives one credit, a model tie half, and opposition zero. The projection exceeds canonical by 4.5 and 4.5 credits on the two passes; versus direct it ties on the first and gains two credits on the repeat. This is a small, outcome-selected subset with dependent pairs and the same reference ratings. It is not an independent candidate confirmation, a calibration test, a population estimate, or evidence of a new human judgment. The projection is derived from the same verdicts as the canonical arm.

[Aggregate](human-repeat-alignment.json) · [Reproducer](human-repeat-analysis.py). With the four retained private inputs, supply `--repeat`, `--plan`, `--first`, and `--reference` paths; the source verifies their fixed hashes and joins. No individual story, prediction or rating is emitted.

Both passes used the same title, story, prompt, schema, requested Sol/high settings and tools-disabled launch recipe. The original repeat process joined successfully; all 24 new native receipts were replayed. Native global instructions were included and title-display/source-pretraining uncertainty remains. These observations do not prove provider backend identity or remote settlement.

The original analysis wrote its prediction freeze after receipt replay, then failed because a local variable was reused. The corrected analysis replays the same saved receipts, verifies that freeze byte-for-byte, and produces the aggregate without any further model calls. Both versions and the failure are retained locally.

[Aggregate](aggregate.json) · [Frozen protocol](PROTOCOL.md). With the separately retained private prediction freeze, run `python -B recount.py PATH` to independently recount the verdict and pair-order totals and check them against the aggregate. The private freeze includes individual records and is not published. See the [49-story human comparison](../hbq-cohesentia-coherence-20261215/) for the distinct alignment study.

## Which orders survive and agree with readers?

The direct score produced the most stable strict rankings, but it also
repeated six orders opposed to the trained-rater means. Compare repeated
agreement with readers and repeated errors separately:

| Method | Same strict order / 66 (95% range) | Correct both / 45 (95% range) | Wrong both / 45 |
|---|---:|---:|---:|
| Canonical | 44 (48.3–81.4%) | 30 (44.7–100%) | 4 |
| Confidence | 61 (83.1–100%) | 39 (65.9–100%) | 5 |
| Direct | 63 (88.3–100%) | 38 (61.7–100%) | 6 |

Neither ties nor reversals count as retained strict orders. In paired
differences, confidence retained 25.8 percentage points more strict orders
than canonical [8.3, 44.3], but 3.0 points fewer than direct [−13.3, +6.7].
Confidence and direct were both correct on 86.7% and 84.4% of strict reader
pairs respectively, a difference of +2.2 points [−11.1, +18.8]. On a
0–100 scale the mean absolute drift difference was +2.27 [+0.70, +3.73]
for confidence minus direct. Apparent ranking gains alone are insufficient
to select the confidence projection.

The 95% ranges are percentiles of 10,000 paired draws (seed 20261223).
Resample six stories with replacement in each original ceiling stratum,
carrying both grades, all methods and the fixed human mean together.
Weight distinct-story pairs by the product of multiplicities; exclude
same-story copies. No draw was undefined. These ranges describe sensitivity
to story selection within the two strata. They cannot capture new readers,
new grading runs or reversals absent from the observed sample. In particular
an all-zero reversal range does not bound future risk.

[Joint aggregate](joint-repeat.json) · [Reproducer](joint_repeat.py).
Run `python -B joint_repeat.py FIRST_STUDY REPEAT_STUDY NEW_OUTPUT.json`
with NumPy and the private study directories containing the four inputs
identified by the alignment analysis above. No source prose is required.

## Could unresolved answers close the gap to direct ratings?

**No, on these 12 stories.** All six unassessed answers concerned
whether difficulty was intentional. Giving each affected reading its
lower bound, reported score or upper bound changed the outcome on only
7 of 45 strict reader pairs. Even the highest net agreement across
these scenarios was .667, below the saved direct rating's .711 and
confidence projection's .756. This holds the other methods fixed.

| On 45 strict pairs | Reported | Range across scenarios |
|---|---:|---:|
| Right both times | 30 | 30–34 |
| Wrong both times | 4 | 3–5 |
| Reversal | 0 | 0–1 |
| Tied twice | 9 | 4–10 |
| Tied once | 2 | 1–8 |
| Net stable | .578 | .578–.667 |

Ranges are separate extrema, not confidence intervals. Three options
at each of six readings give 729 assignments but 324 distinct score
vectors: two observed scores already equaled their upper bound of 100.
Each scenario assigns a score once per reading, not independently for
each pair. A separate reconstruction from the question weights verified
the endpoints, distinct vectors and net range. Of the other 18 readings,
13 marked the question inapplicable, three answered no and two yes.
Do not convert inapplicable answers to failures.

### Compatibility with the current scorer

Replaying the 24 CWR readings with the application code at 97f5389
matched the rendered prompts including title and contract, schemas,
168 normalized verdicts, saved scores and confidence projections.
All passed the optional strict import v7 check. No evidence repairs
were needed. All 24 were scored; 18 were fully assessed. The six
others had .8947 coverage. Import checks structure, not completeness
of assessment or correctness of literary interpretation.

We also matched the original direct prompts and saved ratings, checked
48 distinct recorded sessions and reproduced the joint reader analysis
including resampling. This is a local compatibility check for one
seven-question research bundle under the recorded conditions, not fresh
grading, provider authentication or an independent human confirmation.

Run [contract_replay.py](contract_replay.py) with the private original
and repeat roots and the original research bundle, then
[completion.py](completion.py) with the same two roots.
[Replay counts](contract-replay.json) · [Sensitivity](completion.json)

## Where did the stable gain come from?

Seven of the eight extra net correct orders for confidence over CWR
came from pairs of stories that **both scored 100 on the first CWR pass**.
On the nine such pairs with different reader means, direct and confidence
gave the same order both times, including one shared mistake. Below the
ceiling, confidence reproduced all three persistent CWR mistakes. A
separate enumeration of the ordered pairs confirmed the shared errors.

| First CWR scores | Strict reader pairs / all | CWR right / wrong twice | Confidence | Direct | Confidence minus CWR net [95%] |
|---|---:|---:|---:|---:|---:|
| Both 100 | 9 / 15 | 0 / 0 | 8 / 1 | 8 / 1 | +.778 [.333, 1] |
| Both below 100 | 9 / 15 | 6 / 3 | 6 / 3 | 6 / 2 | .000 [.000, .000] |
| One of each | 27 / 36 | 24 / 1 | 25 / 1 | 24 / 3 | +.037 [.000, .214] |

Net is (right twice − wrong twice) divided by all strict reader pairs
in the row. CWR tied twice on all nine ceiling pairs and changed two
wrong orders into ties across groups. Direct reversed one below-ceiling
pair and confidence reversed one cross-group pair. Other reversals in
the full table occurred on reader ties.

Overall net was .578 [.222, 1] for CWR, .756 [.375, 1] for confidence
and .711 [.273, 1] for direct. The paired confidence advantage was
+.178 [.000, .282] over CWR and +.044 [−.146, .364] over direct.
These post-hoc results do not establish a general gain. Selection by
first score forces CWR to tie initially inside the ceiling group.
Of the 10,000 stratified story draws above, 845 lacked a strict reader
pair inside the ceiling group and 882 lacked one below it. We excluded
those draws only from the affected row. A zero-width range reflects
identical outcomes on these pairs, not certainty about new stories.

## Do recurring criticisms point to the same passage?

All 13 recurring NOs cited overlapping text, but only six repeated the
entire set of located quotations. These 13 judgments came from **five
stories**. The distinction matters for revision: two readings can direct a
writer to the same scene while selecting different details.

| First and second state | Pairs | Located in both | Any overlap | At least half overlap | Share an exact span | Identical nonempty span sets |
|---|---:|---:|---:|---:|---:|---:|
| NO | 13 | 13 | 13 | 12 | 9 | 6 |
| YES | 56 | 31 | 26 | 26 | 22 | 13 |
| CANNOT_ASSESS | 2 | 2 | 2 | 2 | 1 | 1 |
| NOT_APPLICABLE | 6 | 0 | — | — | — | — |
| Different states | 7 | 3 | 2 | 2 | 1 | 0 |

The judge often cited the same passage for **different** questions too.
For each first-reading NO with a repeated NO, compare its highlights with
each other second-reading NO on that story that has a located quotation.
Average those alternatives within each question before averaging across the
12 questions with alternatives. Any overlap occurred in 12/12 matched cases
versus 77.8% across alternatives. A stricter check, added after seeing the
initial overlap, found at least half overlap in **11/12 (91.7%) versus
43.1%**. An independent byte-set recount confirmed these numbers. Counting
unlocated alternatives as misses instead yielded 41.7%. For recurring YES
judgments with located alternatives the stricter comparison was 25/30
(83.3%) versus 20.6%.

Of 212 evidence entries, 152 were exact quotes with one occurrence across
the bound story and title. The other 60 were summaries or untyped evidence.
The comparison uses distinct located spans only. At least half overlap means
one pair of spans in the same source shared at least half the bytes in their
union. The best match can hide disagreement on additional passages. The
questions and their alternatives share stories and often cover related
concepts. These are descriptive results for selected readings, not independent
trials or evidence that a criticism was correct or a suggested edit useful.

[Counts](passages.json) · [Reproducer](passages.py). Run
`python -B passages.py FIRST_ROOT REPEAT_ROOT FRESH_OUTPUT.json` with the
private study directories containing `prepared-v1` and respectively
`live-cohesentia-v1` and `live-repeatability-v1`. The script checks the
matched run and verdict commitment, story and title bytes, and all published
state transitions. It needs no human ratings or provider calls.

## Did opposing answers cite the same passage?

Of 84 matched questions, **four** switched between YES and NO across
three stories, two in each direction. One conflict cited separate
passages. Another cited passages with different boundaries but at least
half their combined byte span in common. Neither had an exact shared
span. The other two conflicts lacked a located artifact quote on at
least one side. These are missing comparisons, not separate passages.
The three remaining changes were NO to CANNOT_ASSESS twice and NO to
NOT_APPLICABLE once. They do not count as opposing judgments.

We replayed the editorial findings view with `--conflict-evidence` and
source locations in both reading orders. The same four relations were
reported in both directions and matched a separate byte-offset count.
Only story quotes count here; titles are checked for ambiguous matches.
This verifies the display on these records, not which reading is correct
or whether editing improves the story.

Run `python -B conflicts.py FIRST_STUDY REPEAT_STUDY REGISTRY BUNDLES`
with the historical catalog and the same roots used for the passage
analysis. The [reproducer](conflicts.py) rebuilds the compiled bundle,
checks it against each run, and reports [aggregate counts](conflicts.json)
without emitting passages, questions or individual results. No new grades.

## Could an edit affect another criterion?

In 24 readings of 12 stories, **9 of 33 NO judgments** cited a passage
also cited for a YES on a different question in the same reading.
Four stories contributed all 14 question links. Three links had an
exact span in common; 11 had different boundaries but shared at least
half the union in bytes. Three directed question pairs recurred on
both readings of the same story. Recurring links need not use identical
wording. These are leads for inspection, not evidence that a change
would damage a strength.

The same check found **eight groups of NO judgments** across four
stories where at least two different questions cited exactly the
same artifact span in one reading. Two groups repeated with the same
span and question set on both readings. Each appearance counts toward
the eight. A question can cite multiple passages. These groups help
organize review; they do not establish redundant criteria or justify
changing weights.

Append `--shared` to the preceding reproducer command to compare
the [shared passage view](../../docs/judging.md#what-else-might-an-edit-affect)
with an independent search for unique literal quotes in both reading
orders. Title matches cannot create a link. A NO can link to multiple
YES questions; zero links also includes missing or ambiguous evidence.

## Should shared citations count only once?

**Keep the questions separate.** Capping repeated NO citations changed
four of 12 scores on the first pass and three on the repeat. Mean drift
fell by half a point, but none of the 66 rankings changed on either
pass. Applying the cap to YES as well changed just one ranking, on a
reader tie. That introduced a reversal between passes.

| Rule | Reader credit first → repeat | Right / wrong twice | Strict both in same order / reversed / tied once / twice | Mean drift | Ceiling first → repeat |
|---|---:|---:|---:|---:|---:|
| Canonical | .767 → .789 | 30 / 4 | 44 / 0 / 7 / 15 | 4.00 | 6 → 7 |
| Cap NO | .767 → .789 | 30 / 4 | 44 / 0 / 7 / 15 | 3.50 | 6 → 7 |
| Cap NO and YES separately | .767 → .789 | 30 / 4 | 44 / 1 / 6 / 15 | 3.59 | 6 → 7 |
| Confidence | .867 → .889 | 39 / 5 | 61 / 2 / 2 / 3 | 3.60 | 0 → 0 |
| Direct | .867 → .844 | 38 / 6 | 63 / 1 / 2 / 0 | 1.33 | 0 → 1 |

Drift is in percentage points of scale range. No score hit the floor.
Credit and recurring right/wrong counts use the 45 strict reader pairs;
stability counts use all 66. Both caps had zero change in credit and
net stable agreement against canonical in every stratified bootstrap
draw because every strict reader pair retained its prediction. This
does not imply zero uncertainty on new stories.

The [development protocol](CAP.md) splits question weight over distinct
located story spans and retains the largest share per identical span
within a verdict. Unlocated questions retain their own weight.
The [screen](cap.json) failed. Run `python -B cap.py FIRST_STUDY REPEAT_STUDY`
with the two study roots above. A separate literal quote search and
fractional recount reproduced both candidate scores on all 24 readings.
These reuse the same answers, not additional judgments.

## Would a repeat help decide which rankings to show?

A post-hoc decision analysis displays a ranking only if both passes give the same strict order. On the 45 pairs whose reader means differ, the two-pass canonical, confidence-projection and direct gates respectively show **30 correct / 4 wrong / 11 withheld**, **39 / 5 / 1**, and **38 / 6 / 1**. Withheld rankings are not counted as correct.

For a one-call control, retain the first direct judgment's largest absolute score gaps at the same coverage. Fractionally splitting the boundary-gap ties yields expected correct/wrong counts of **179/6 / 25/6** at 34 shown, and **77/2 / 11/2** at 44 shown. Those fractions describe averaging over tied boundary choices, not observed partial rankings. The confidence gate has one more correct order than the two-direct-pass gate at 44 shown; its advantage over the one-pass gap control is half an expected pair. Canonical withholds nine first-pass ties and two first-pass errors. The two-pass confidence and direct rules each withhold one pair, respectively a first-pass error and a first-pass correct order.

This small, selected, post-hoc sample offers little reason to double judgments solely to decide which rankings to display. Its pairs reuse 12 stories and the same trained-rater means, and the two passes are not independent human assessments. It does not establish confidence calibration, general reliability or independent validation. [Aggregate](selective-ordering.json) and [reproducer](selective-ordering.py) use the same four retained, hash-bound private inputs described above; an independent recount matched the counts. No new model judgment or reader rating was used.
