# Evidence census C: retained LAMP Batch-3/5

## Did repeated rankings agree with professional writers?

On ten shared within-group comparisons, both historical judges using R391 scored
**.50 on the repeat** against the three assessors' majority. R391 is a
five-module profile selected on opened labels. These four groups are
development data, not a test of canonical CWR or fresh confirmation.

| Historical judge and rule | First → repeat credit | Correct twice / wrong twice | Reversed / one tie / both tied | Mean absolute change (0–100) | Repeat credit, omit one group |
|---|---:|---:|---:|---:|---:|
| Grok · baseline | .55 → .30 | 3 / 4 | 2 / 1 / 0 | 2.85 | .286–.333 |
| Grok · scene variant | .60 → .30 | 3 / 4 | 3 / 0 / 0 | 2.88 | .286–.333 |
| Grok · R391 | .55 → .50 | 5 / 4 | 0 / 1 / 0 | 3.42 | .429–.571 |
| Sol · baseline | .70 → .50 | 5 / 3 | 2 / 0 / 0 | 5.70 | .286–.571 |
| Sol · scene variant | .70 → .40 | 4 / 3 | 3 / 0 / 0 | 5.17 | .286–.444 |
| Sol · R391 | .60 → .50 | 4 / 3 | 3 / 0 / 0 | 5.41 | .286–.571 |

All methods in the table use the same ten pairs. A model tie receives
half credit against a strict majority. Of 12 passages in four triplets,
11 have scores on both passes for both judges. Neither judge hit an exact
or near endpoint (outer tenth) in its 22 matched scores per rule. Under
R391 the judges never gave opposing strict orders on the first pass (one pair had
a tie), but opposed each other on four repeat pairs. This between-judge
comparison is distinct from the within-judge reversals above.

The four groups contribute three, three, three and one shared pairs.
The [repeat index](../competitor-interim-20261214/repeat-index.csv) also
reports sensitivity to omitting one group for strict order retention,
drift and correct orders on both readings. For R391, Grok retained
86–100% of strict directions measured against all remaining pairs and
Sol retained 57–86%. Drift ranged from 2.82 to 3.76 points for Grok
and 4.08 to 6.53 for Sol across the remaining passages. These ranges
are sensitivity checks, not confidence intervals.
One unadmitted Sol packet left 39/47 answers for a passage; its two comparisons are
missing, not ties. Across all 12 available Grok pairs under R391, five orders
were correct twice, five wrong twice, one reversed and one changed tie
state. Adding scene construction produced no repeat gain over the
baseline. R391 improved repeat agreement for Grok only, with greater
score drift. It retained fewer correct Sol orders than the baseline.
Neither alternative merits promotion.

### Could the missing Sol answers reverse that decision?

**No, for these three historical rules on these four groups.** All
eight absent answers belong to the freshness module. Across every
scorable completion, baseline kept five correct orders on both readings
and each alternative kept four. Scene lost one repeat order versus
baseline; R391 tied baseline or lost one. These are hypothetical
bounds on all 12 comparisons, not additional admitted grades.

| Rule | Repeat credit | Right twice | Wrong twice | Flips | Net correct twice minus baseline (count) |
|---|---:|---:|---:|---:|---:|
| Baseline | .500–.583 | 5 | 3–4 | 3–4 | — |
| Scene | .417–.500 | 4 | 3–4 | 4–5 | −1 |
| R391 | .500–.583 | 4 | 3–4 | 4–5 | −2 to −1 |

Hold the 39 admitted answers fixed and enumerate YES, NO or excluded
for each missing question. The historical projection ignores both
nonbinary verdicts. If all eight are excluded there is no module
denominator; the passage remains unscorable. For the other 6,560
assignments, use the same answers for both affected pairs and all
rules before differencing. None produced a repeat tie. An independent
calculation with rational weights enumerated 167 distinct attainable
module scores and matched the credit and recurring right/wrong bounds.
These ranges describe sensitivity to missing answers, not sampling
uncertainty or the likelihood of a particular completion.

Run [completion_bounds.py](completion_bounds.py) with the same two
arguments as the profile reconstruction below. In the [aggregate](completion-bounds.json),
divide repeat half-points by 24 for credit. The unknown-exit request
remains unadmitted. The observed comparison still uses ten shared pairs.

The baseline equally averages five historical module points (weighted
YES share among YES/NO answers). The scene variant gives that baseline
seven eighths and the separately weighted scene module one eighth.
R391 reweights the baseline modules instead. These are historical
diagnostic rules, not the production short-form score. They share the
same answers within a reading, so three rules do not triple the sample.

[Matched profile results](profile-comparison.json) ·
[Reconstruction](profile_comparison.py). After generating the private
census below, run `python -B profile_comparison.py LAMP_ROOT PRIVATE_SLOTS_JSON`
with the repository dependencies and original catalog paths available.
The reconstruction verifies the census join, compiles the 47 question
weights from hash-checked historical catalogs, matches the two original
first-pass scores and all 47 complete R391 scores, and checks historical
repeat drift and stability before restricting to common pairs. A separate
recount using integer weight units, exact fractions and original assessor
orders matched both pass credits and recurring correct and wrong counts
for all six rows.

[Aggregate](matched-preference.json) · [Reproducer](matched_preference.py).
Run `python -B matched_preference.py LAMP_ROOT` on the retained study
directory. Five pinned historical files bind selected passages, repeat
identities, the prior repeat summary, R391 scores, original predictions
and previously opened majority decisions. An independent recount from
the three assessor orders reproduced both judges' counts. No new labels,
provider calls, native admission or repair are involved.

## Can four agreeing rankings screen out mistakes?

**No reliable screen here.** Require both historical judges to give
the same strict ranking on both readings. R391 would show six of ten
comparisons. Three agreed with the professionals' majority and three
opposed it. Two of those three errors opposed **all three assessors**,
as a separate recount from the historical R391 scores and vote counts
confirmed. Withholding the other four does not turn them into successes.

| Rule | Both judges right / wrong, first | Both right / wrong, repeat | All four right / wrong | Withheld | Net over 10 [omit one group] |
|---|---:|---:|---:|---:|---:|
| Baseline | 5 / 3 | 2 / 4 | 2 / 3 | 5 | −.10 [−.286, .000] |
| Scene variant | 6 / 3 | 1 / 4 | 1 / 3 | 6 | −.20 [−.286, −.111] |
| R391 | 5 / 4 | 3 / 3 | 3 / 3 | 4 | .00 [−.286, .143] |

On the eight pairs with unanimous professional votes, all four orders
were right / wrong on 1 / 2 pairs for baseline, 0 / 2 for scene, and
2 / 2 for R391. Restricting to these eight is a follow-up sensitivity,
not a new test. No rule had more unanimous hits than unanimous errors.

The first two columns measure agreement between judges at a single
reading. Across both readings we withhold any tie, then any change of
direction, then any persistent opposition between the judges. Those
counts were 1/3/1, 0/5/1 and 1/3/0 respectively. Net divides unanimous
hits minus unanimous errors by **all** matched comparisons left after
any omission. The ranges are sensitivity to four groups, not confidence
intervals. See the `agreement` section in the [same aggregate](profile-comparison.json)
and use the profile reconstruction command above. No new grading.

## Can compatible images still be clichés?

**Yes in the saved judgments.** On four of 11 passages both judges
twice passed image compatibility while failing the check for default
metaphors. On one passage both judges twice passed compatibility but
flagged excessive ornament. These are different questions. Agreement
on either does not show that the judgments were correct.

The [earlier synthetic check](../hbq-figurative-hinge-control-first-confirmation-v1-public-result-v1/README.md)
matched its expected state on all 18 attempts across six cases. Its
instruction asks whether the text connects apparently opposing images.
The LAMP question also asks whether the images cooperate rather than
compete. On these passages the judges agreed on compatibility on only
6/11 first readings and 9/11 repeats. The historical exercises differ
in texts, question context and grading conditions.

| Question / judge | YES first → repeat / 11 | Same answer / 11 | Professional credit first → repeat | Right / wrong / tied twice / tied once |
|---|---:|---:|---:|---:|
| Compatibility / Grok | 6 → 5 | 10 | .55 → .45 | 1 / 1 / 6 / 2 |
| Compatibility / Sol | 9 → 7 | 9 | .50 → .55 | 1 / 2 / 4 / 3 |
| Avoids default metaphors / Grok | 0 → 0 | 11 | .50 → .50 | 0 / 0 / 10 / 0 |
| Avoids default metaphors / Sol | 0 → 1 | 10 | .50 → .40 | 0 / 0 / 8 / 2 |
| Proportion / Grok | 7 → 6 | 10 | .45 → .35 | 2 / 3 / 3 / 2 |
| Proportion / Sol | 3 → 4 | 10 | .30 → .30 | 1 / 4 / 3 / 2 |

All matched states were binary; NO counts are 11 minus YES. Rank YES
above NO on ten within-group pairs, giving ties half credit. No strict
order reversed. Grok repeated the same default-metaphor verdict on every
passage and distinguished none. Sol's proportion check repeatedly
favored the professionally preferred passage once and its rival four
times. Omitting one group left its credit between .214 and .357 on
either pass. Professionals rated overall passage quality, not metaphor
use. Do not invert a criterion on this evidence.

This post-hoc analysis uses the same four groups as the score comparison.
Compatibility and proportion had four readings on all 12 passages;
the default-metaphor check lacked one Sol repeat. Restrict all three to
the common 11. Omitting one group put the fraction consistently passing
compatibility but failing default metaphors at .125–.500. These are
sensitivity ranges. The [38-bank inventory](../hbq-lamp-applicability-development-20261020/README.md)
provides the exact question text checked in the saved prompts, not
another set of repeated judgments.

Run [figurative.py](figurative.py) with `PRIVATE_SLOTS_JSON LAMP_ROOT`
for the [aggregate](figurative.json), including transition tables and
omission ranges. A separate reconstruction of the historical banks
matched pass counts, pair credit and repeated strict outcomes.

## When both judges repeat themselves but disagree

Both judges kept their own answers while giving **opposite YES/NO
judgments on 32 of 556** shared passage-question slots. They held the
same state throughout on 429 slots, held different states involving
applicability or assessment on two, and changed at least one answer on
93. A repeatable verdict can therefore be specific to one judge.

| Comparison | Same state / 556 | Four-state κ | YES vs NO / both assessed | Both NO | Agreement omitting one group |
|---|---:|---:|---:|---:|---:|
| Grok first → repeat | 504 | .831 | 49 / 519 | 207 | .904–.908 |
| Sol first → repeat | 506 | .831 | 42 / 518 | 179 | .904–.916 |
| Grok vs Sol, first | 467 | .706 | 82 / 519 | 174 | .822–.867 |
| Grok vs Sol, repeat | 482 | .757 | 66 / 516 | 183 | .853–.887 |

Where both initially said NO, each repeated NO on 166/174 slots and
both did so together on 159/174. Where the other judge initially said
YES, Grok repeated its NO on 40/62 and Sol on 13/20. These are recorded
states, not confirmed defects or evidence that acting on them helps.

Persistent binary disagreement affected 18 of 47 questions. The
largest counts were language emphasis (5/12 passages across three groups),
syntax (3/12 across two) and character particularity (3/12 across three).
These are leads for checking criterion wording and evidence, not grounds
to remove difficult questions. The professional rankings above concern
passages, not individual verdicts.

The planned 12 × 47 slots include eight missing Sol repeats. Unlike
the score comparison, this analysis keeps the 39 available questions
on the incomplete passage. Matching uses original request ordinals
and source, group, prompt, schema and question commitments. A separate
source-hash and question-ID join reproduced all four transition tables
and the original unmatched-denominator agreements (512/564 Grok,
506/556 Sol). Omission ranges are descriptive, not confidence intervals:
passages share four groups and judgments share packets. The original
runtime limitations below still apply.

[Aggregate including module counts and state transitions](judgment-stability.json)
· `python -B judgment_stability.py PRIVATE_SLOTS_JSON` uses the same
private census output as the profile reconstruction.

## Did judges who consistently disagreed cite different text?

Sometimes. Of 32 persistent YES/NO conflicts, 29 had a uniquely locatable
quote in every reading. In ten, the judges cited disjoint text both times;
in nine, their citations overlapped both times. **Finding the same passage
does not resolve every disagreement.** A revision report should show both
citations and the disputed criterion before recommending a change.

| Four readings | All slots | All four located | Overlap twice | Once | Disjoint twice | Disjoint twice, omit one group |
|---|---:|---:|---:|---:|---:|---:|
| Stable opposite votes | 32 | 29 | 9 | 10 | 10 (34%) | 25–39% |
| All YES | 241 | 228 | 148 | 56 | 24 (11%) | 10–13% |
| All NO | 159 | 139 | 108 | 24 | 7 (5%) | 4.7–5.4% |

Each cycle compares judges on the same question and passage. A match needs
one shared character between any two uniquely located literal quotes. Requiring
five shared alphanumeric characters leaves the conflict counts unchanged.
Within judge, conflict citations overlapped across readings in 30/30 locatable
Grok pairs and 28/31 Sol pairs. Missing quotes and quotes without a unique
match are unavailable, never counted as disjoint. A reference may still be
useful without a quote. The [full counts](quote-stability.json) include 93
changing slots, 29 shared inapplicable and two other disagreements (556 total);
absent count keys mean zero. Omission ranges use the four groups, not
independent questions. This exploratory comparison cannot establish which
vote is right, whether quotes support the same claim, or a causal effect.

Run `python -B quote_stability.py PRIVATE_SLOTS_JSON LAMP_ROOT` with the
retained LAMP directory under the control root. This rechecks the census
index, source and terminal bytes and normalized verdict hashes. A separate
source/question join using character sets reproduced all nine overlap counts.

## Census scope and reproduction

This provider-free projection reads only the descriptor's retained plans, source artifacts, collection roots, receipts and code bytes. Historical collectors and admission readers are never imported or executed. It adds the main Batch-3/5 native leaf joins and the separately identified planned-repeat joins to the partial census begun in passes A and B. Earlier LAMP collections remain unresolved.

The main denominator is 522 planned requests per endpoint and 8,107 observed accepted leaves. Planned repeats have 72 requests per endpoint and 1,120 observed leaves, which are not extra human-alignment votes. Preserve all 29 source groups, including the separately retained 25 admitted and four excluded groups. Only two excluded groups have unadmitted requests; two retain complete request leaves but fail the historical score/admission criteria, which this census does not recompute. The 1,188 client sessions include 1,178 accepted native identities, two unadmitted Sol native identities, and eight Grok slots classified definitely not contacted.

Sol main 57 keeps its original controller failure and its independently pinned local schema repair. Main 68 and repeat 21 stay unknown-exit, unadmitted and no-resend. Planned-repeat IDs and original ordinals remain distinct even when prompt or source bytes are identical. Accepted leaves preserve request and question order. The adapter fails on missing or mismatched pins, overlapping ordinal lineages, wrong native identities, altered leaf order, or changed intent, contact, terminal or repeat-parent bindings.

Run from the repository with its Python environment:

```powershell
.\.venv\Scripts\python.exe -B evaluation-results/hbq-evidence-census-pass-c-v1/census.py --control-root <private-control-root> --output-root <fresh-private-descendant> --dry-run
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_evidence_census_pass_c.py
```

The dry run validates the complete projection and prints canonical JSON-object digests without writing output. Omitting `--dry-run` creates a fresh output directory outside the repository and retained LAMP tree; existing output is never overwritten. `census.json` contains aggregates, hashes and allowlisted source locators. `private-slots.json` remains task-local and contains hashed slot/source/native identities, ordered leaf identities and verdicts, original repeat ordinals and planned-repeat IDs, and immutable lineage commitments. Neither export includes prose, rater IDs, raw native UUIDs or absolute input paths. No public observed summary is generated here.

This remains a partial census. Retained contact admissions are local controller evidence, not a physical-contact count. Grok broker receipts commit native envelope hashes without materializing those envelopes here. Historical Sol requested settings do not establish native model/effort attestation. Plan and collection runner hashes are retained separately rather than treated as an identical full execution contract. Source bytes are read only for their hashes; unused preferences, rankings and rationales are not projected.
