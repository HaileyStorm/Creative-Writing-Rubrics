# HANNA Fresh88: closer scores did not mean better choices

The historical descendant 13 reduced mean absolute error on both
endpoints. **Do not infer that it was better at choosing between
stories.** On fully covered stories the Sol judge lost .153 in
dimension ordering credit and Grok gained only .005. The historical
baseline is the parent prompt, not the current full CWR rubric.

| Scope / judge | MAE baseline → child | MAE change [95%] | Dimension credit baseline → child | Credit change [95%] |
|---|---:|---:|---:|---:|
| All 19 / Grok | 1.257 → .938 | −.319 [−.507, −.101] | .454 → .472 | +.018 [−.097, .130] |
| All 19 / Sol | 1.427 → 1.244 | −.183 [−.272, −.091] | .696 → .601 | −.095 [−.254, .093] |
| Complete 16 / Grok | 1.242 → .944 | −.298 [−.500, −.063] | .435 → .440 | +.005 [−.141, .140] |
| Complete 16 / Sol | 1.355 → 1.211 | −.143 [−.266, +.001] | .734 → .581 | −.153 [−.275, −.041] |

Compare only within prompts. On the 19 stories, 17 pairs × six
dimensions gave 87 strict reader orders and 15 ties. Seven of eight
prompts contributed comparisons. On the 16 stories, 15 pairs gave 77
strict orders and 13 ties; five of seven prompts contributed. Average
within each eligible prompt, then weight prompts equally. A constant
gets .500 by tying. MAE also includes singleton prompts. Changes are
child minus baseline; negative helps MAE but hurts ordering.

| Scope / judge | Baseline right / tied / wrong | Child right / tied / wrong | Floor baseline → child |
|---|---:|---:|---:|
| All / Grok | 27 / 35 / 25 | 29 / 46 / 12 | 9 → 0 |
| All / Sol | 62 / 8 / 17 | 56 / 8 / 23 | 1 → 0 |
| Complete / Grok | 26 / 27 / 24 | 28 / 37 / 12 | 8 → 0 |
| Complete / Sol | 57 / 6 / 14 | 50 / 7 / 20 | 0 → 0 |

Floors count zero scores out of 114 or 96 dimension scores per method;
none reached five. The first analysis includes incomplete responses
with saved numeric values, following historical scoring. Grok had two
incomplete baseline cells and no incomplete child cells. Sol had one
in each arm. Three distinct stories lacked full coverage across the
four combinations. Removing them also changes the prompt mix.

## Agreement across judges

On all 102 dimension comparisons, strict agreement fell from 39 to 34
and reversals from 15 to 4. Single ties rose from 44 to 60; both tied
on four under each prompt version. Both judges were right on 25 → 24
and wrong on 10 → 8 strict reader comparisons. Mean absolute distance
between judges rose from .489 to .554 points. These are different
judges, not repeated grades from one judge.

For the secondary ranking of six-dimension means, Grok fell from .464
to .310 (change −.155 [−.476, .107]) and Sol from .690 to .333
(−.357 [−.714, −.071]). Both judges got seven pairs right together
under both versions by count, but shared errors rose from two to four.
The [aggregate](aggregate.json) includes complete-case results and
leave-one-prompt-out ranges. All intervals resample prompts 10,000
times, conditioning on saved grades and reader means. The small number
of prompts and retrospective analyses limit inference.

## Did the child get better at matching scores to stories?

**No clear improvement.** Even when each story gets a randomly
assigned score vector from its own prompt, expected error falls by
.325 on Grok and .171 on Sol, close to the observed reductions of
.319 and .183. A fixed 3 had the lowest observed error but cannot
distinguish any stories.

| Predictor, 19 stories | MAE | MAE minus fixed 3 [95%] | Random assignment MAE | Dimension credit [95%] | Ties / 87 |
|---|---:|---:|---:|---:|---:|
| Fixed 3 | .795 | — | .795 | .500 | 87 |
| Historical HBQ mapping | 1.206 | +.411 [.260, .542] | 1.176 | .400 [.286, .518] | 36 |
| Longer story | — | — | — | .723 [.471, .963] | 0 |
| Grok parent | 1.257 | +.462 [.142, .743] | 1.292 | .454 [.281, .592] | 35 |
| Grok child | .938 | +.142 [−.083, .368] | .967 | .472 [.290, .598] | 46 |
| Sol parent | 1.427 | +.632 [.358, .911] | 1.454 | .696 [.579, .796] | 8 |
| Sol child | 1.244 | +.449 [.226, .689] | 1.282 | .601 [.490, .714] | 8 |

For each prompt, average absolute error over every pairing of a
prediction vector with a reference vector, including the correct
pairing. This gives the exact expected error under uniform permutation.
Subtract observed error to measure the benefit of matching the scores
to their own stories. Child minus parent benefit was −.005 [−.041,
.027] on Grok and +.011 [−.016, .050] on Sol. Singleton assignments
cannot change. Even on the 16 stories with complete direct responses,
the changes were −.010 [−.051, .025] and +.013 [−.018, .057].
This controls for prompt and score distribution, not familiarity with
the text or the reason the distribution changed.

**Reference overlap.** None of the 19 schedule item IDs matched the
[Fresh88 development analysis](../hbq-human-alignment-v3-fresh88-analysis-v1/README.md)
IDs. But every scheduled story matched exactly one generated development
record by SHA-256 of both UTF-8 story and prompt. All eight prompt groups
and all 114 reader means matched too. Both candidate payloads were
checked. Treat this as reuse of existing development material, not an
independent corpus. This does not prove who saw which labels before
candidate selection.

Use the historical [diagnostic conversion](../hbq-human-alignment-v3-fresh88-analysis-v1/DEVELOPMENT_CALIBRATION.md)
of each mapped fraction p to 1 + 4p. Only 83/114 mappings were fully
covered, and only three stories had all six fully covered. Retain all
finite scores; the direct-response coverage filter does not fix missing
rubric coverage. The earlier rubric run differs in protocol and budget.
Word count uses whitespace tokens. Its high credit depends on the
prompt mix and does not justify rewarding length. No repeat grades.

Run [matched.py](matched.py) with the four arguments below and the
development analysis's pinned items.jsonl as a fifth argument.
[Results](matched.json) include the restricted sample. A separate
enumeration of all permutations within each prompt and reader-oriented
pair recount verified both samples' point estimates. These are post-hoc
controls following the original ordering analysis.

## When two full-rubric judges agree, are they right?

**Often not on this development panel.** Among 80 generated Fresh88
stories, the historical Grok and Sol full scores gave the same strict
order on 37 of 67 within-prompt pairs. Both matched the reader order
on nine and opposed it on 28. They reversed each other on ten, tied
on one side on 18 and tied on both sides on two. No reader means tied.
These are overall story scores, not the six mapped dimensions above.

Larger prompt groups contribute more pairs. Both right minus both
wrong per pair was −.284. Giving each of the 24 comparable prompts
equal weight instead gave −.088 [−.303, .142]. The estimate stayed
negative after each single prompt omission (−.135 to −.048), but the
bootstrap range includes positive values. These data do not justify
reversing the scoring rule or using agreement as an acceptance test.

| Scope / method | Grok credit | Sol credit | Both right / wrong | Opposite / one tie / two ties | Mean distance (% of range) |
|---|---:|---:|---:|---:|---:|
| Generated 80, full | .451 [.316, .590] | .495 [.330, .665] | 9 / 28 | 10 / 18 / 2 | 10.67 |
| Matched 19, full | .464 | .560 | 1 / 6 | 4 / 6 / 0 | 9.00 |
| Matched 19, direct parent | .464 | .690 | 7 / 2 | 5 / 3 / 0 | 7.08 |
| Matched 19, direct child | .310 | .333 | 7 / 4 | 3 / 3 / 0 | 6.35 |

On the matched 17 pairs, longer-first earned .714 and constant .500.
The direct parent minus full difference was .000 [−.429, .357] on
Grok and +.131 [−.476, .690] on Sol. On the 15 pairs with complete
direct coverage, length alone matched all 15 reader orders. That
subset covers just five comparable prompts. Do not reward length.

Full scores hit zero on 47/80 Grok and 17/80 Sol stories and never
hit 100. The 15 singleton prompts contribute to endpoints and distance
only. Credit weights prompts equally and gives half for a predicted tie.
The reference averages three ratings on each of six dimensions. For
direct judgments average the six scores **before** comparing stories.
Budgets, prompts and historical execution conditions differ. These
are inter-judge comparisons, not same-judge repeats or a test of the
current scoring system.

[Design](JUDGES.md) · [Results including paired ranges](judges.json).
Run [judges.py](judges.py) with the five matched.py arguments followed
by the [paired projection directory](../hbq-human-alignment-supplemental-providers-fresh88-baseline-v1/README.md).
The manifests bind both projections. Match by ID: 85 of 88 positions
differ, but all 88 execution ordinals, group IDs and stored Sol scores
agree after joining. A separate execution-ordinal join and reader-first
enumeration verified the 67-pair partition. No raw sessions were rerun.

## Why did 64 scores hit zero?

**All 64 had positive base scores.** Deductions exceeded the earned
points, and the floor clipped every negative result to zero. The
recorded upper bound still exceeded zero in one Grok and nine Sol
reports. A zero does not mean the judge found no strengths.

The [proportional alternative](FLOOR.md) treated a deduction of eight
points as 8% of earned points, for example. It removed every zero.
It also raised the number of pairs both judges got wrong from 28 to
37, exactly offsetting nine additional pairs both got right.

| Stage | Grok / Sol credit | Grok / Sol nonpositive | Both right / wrong | Opposite / tied at least once |
|---|---:|---:|---:|---:|
| Base before deductions | .485 / .511 | 0 / 0 | 18 / 35 | 14 / 0 |
| Deduct points before floor | .453 / .469 | 47 / 17 | 17 / 35 | 15 / 0 |
| Recorded final | .451 / .495 | 47 / 17 | 9 / 28 | 10 / 20 |
| Proportional | .467 / .511 | 0 / 0 | 18 / 37 | 12 / 0 |
| Omit incomplete-work deduction, exploratory | .472 / .469 | 9 / 7 | 18 / 35 | 13 / 1 |

Credits weight 24 comparable prompts equally. Pair counts pool 67
reader orders. On Grok the floor hid 11 correct and seven wrong orders;
on Sol it hid one correct and three wrong. Proportional minus recorded
credit was +.015 [−.091, .128] and +.016 [−.063, .120], respectively.
Neither passed the screen. Excluding four provisional Sol reports on
both sides left 76 stories and 55 pairs; gains were +.035 [−.076, .146]
and +.021 [−.059, .125]. No new grades or weight changes.

**Which deduction mattered most?** The historical unflagged-incomplete
penalty applied to 79/80 Grok and 78/80 Sol stories. Removing just that
deduction would lift 38 and 10 scores above zero, respectively. Removing
only repetition would lift 13 and six, and removing only purple prose
would lift two and seven. These sets can overlap. The incomplete-work
check was added after seeing the floor results. Omitting that deduction
changed credit by +.020 [−.099, .133] on Grok and −.026 [−.072, .002]
on Sol. The counts alone cannot establish whether a story was unfinished.

Run [floor.py](floor.py) with the primary items.jsonl, paired projection
directory, Grok development run directory and Sol runs directory.
[Results](floor.json) include paired intervals and transitions. All
160 score files matched the historical projections. A separate decimal
calculation reproduced all stage credits and shared correct and wrong
counts with and without provisional reports.

## Did the judges receive the completion declaration?

**The task files declared all 80 pieces complete short stories, but
the saved penalty prompts did not carry that declaration in its
structured form.** Neither the field name `completion_status` nor
the exact scope phrase “complete short story” appeared in the 320
accepted prompts covering these questions, including nine second
attempts. This does not exclude other clues in the supplied text.

| Historical incomplete-work check | Grok NO / 80 | Sol NO / 80 | Both NO / 80 |
|---|---:|---:|---:|
| Disclosure of partial status | 70 | 69 | 67 |
| Closure of the requested unit | 79 | 77 | 77 |
| Absence of accidental truncation | 63 | 64 | 59 |

All three failed together in 62 Grok and 61 Sol readings, including
42 of 47 and 14 of 17 zero scores. Disclosure was never the only
failure. Holding the other verdicts fixed and excluding disclosure
from the assessed denominator removed **none** of the 157 nonzero
incomplete-work deductions. It reduced eight Grok deductions and
increased one because that question had passed. Sol deductions did
not change. This arithmetic cannot predict how judgments would change
if the declaration were supplied explicitly.

For comparison, the [current runner](../../src/hbqrs/runner.py) includes
declared scope and completion status in fresh task-contract prompts.
Rendering the three questions locally with each of the 80 contracts
included both fields. Legacy resumes preserve their prior format.
The [long-form instructions](../../src/hbqrs/longform_runner.py) mark
completion-only checks inapplicable for excerpts and works in progress.
Accidental truncation is distinct from missing future closure under
the [standard](../../docs/HBQ_RS_STANDARD.md). This is a check of
instructions, not evidence that today's judges follow them or that
the historical stories were actually unfinished.

Run [completion.py](completion.py) with the four floor.py arguments
and the historical development input directory containing one task
contract per item. [Aggregate](completion.json) keys use status,
unit, truncation order and Grok then Sol. The script verifies contract
and prompt hashes and checks accepted answers against all 160 scores.
A separate count from verdict files reproduced both distributions.

## Evidence and reproduction

[Protocol](PROTOCOL.md) frozen after historical results were public.
No new confirmation, provider access, runtime promotion or claim of
unseen human references. This analysis does not establish native
contact counts. It checks saved outputs, not a new admission decision.

Run `python -B analyze.py FREEZE GROK SOL GROK_COLLECTOR` with the
private schedule directory, two run directories and collector file.
[Analysis](analyze.py) uses the historical [Grok normalization](../hbq-human-alignment-optimizer-v5-f20-confirmation-grok-replay-v2-native-json-normalization/README.md)
and checks Sol receipts plus the [previously recovered terminal message](../hbq-human-alignment-optimizer-v5-f20-confirmation-sol-reconcile-v3-final-message/README.md).
All 32 published prompt MAEs matched. Reference means are restored to
thirds only when they round-trip to the stored value. A separate count
oriented by the reader answer using decimal model scores reproduced
all 16 ranking estimates and their correct, tied and wrong counts.
