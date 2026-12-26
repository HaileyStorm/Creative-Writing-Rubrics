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
