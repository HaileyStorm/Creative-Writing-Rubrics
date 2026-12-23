# Revision utility: complete later-cycle diagnostics

27 October 2026

The two clean roots in this subset show no consistent CWR-feedback advantage over strong generic feedback. Mean direct choices are even, but the choices disagree between AB and BA presentation in both cycles. HBQ, holistic and compact scores give equal CWR-versus-generic means. These are model-evaluated revision diagnostics; human utility is unmeasured.

## Scope

The original twelve-root program remains incomplete; its repeated roots have three registered cycles. This post-result view selects every complete, tools-qualified root-cycle at registered cycles 1 and 2: one story, one excerpt and one poem. Each root has an unchanged original, a generic-feedback revision and a CWR-feedback revision. The three source commitments differ within each triple.

The fixed selection contains 432 saved Sol requests: 342 HBQ packets, 54 scalar requests and 36 bidirectional pair orders. It supplies 18 complete HBQ banks. The clean story/poem stratum has two roots and 270 requests; the excerpt contributes one root and 162 requests in a separate stratum because its generic revision has a disclosed schema-recovery execution exception. Cycles repeat the same roots and artifacts.

Membership was frozen from completeness and qualification metadata before this analysis reopened cached numeric values. Historical project results were already available. This is a descriptive subset, with one root per form; it is not unused confirmation. Older tools-unproven cells, five semantic rejections and the unresolved attempt remain excluded and retained.

## CWR feedback versus generic feedback

Direct choice is oriented toward the CWR revision: 1 selects CWR, 0 selects generic, and 0.5 is a tie. Each mean summarizes two orders in each of two dependent cycles. Scalar differences are CWR minus generic on each instrument's native scale.

| Form | Stratum | Mean direct choice | Cycles with AB/BA disagreement | HBQ difference | Holistic difference | Compact difference | Preservation difference |
|---|---|---:|---:|---:|---:|---:|---:|
| Story | Clean | 0.5 | 2 of 2 | 0 | 0 | 0 | 0 |
| Poem | Clean | 0.5 | 2 of 2 | 0 | 0 | 0 | -0.5 |
| Excerpt | Disclosed exception | 1.0 | 0 of 2 | 0 | 0 | 0 | 0 |

The clean mean of 0.5 does not represent stable ties: the direct choices disagree across presentation orders. The exception excerpt favors CWR in direct choices but supplies no clean replication of that result.

For the story, both revision arms receive mean direct choice 1.0 against the original, while all four scalar differences are zero. For the poem, generic versus original receives 1.0, while CWR versus original averages 0.5 with order disagreement in both cycles. Both poem revisions score two HBQ points below the original. These disagreements between instruments limit any improvement interpretation.

The aggregate includes all nine form-by-comparison summaries, native-scale floor/ceiling counts, affine near-extreme counts, distinct-score counts and equality across the two cycles. Forms and the exception stratum stay separate. Pair choices are model judgments, not a quality oracle.

## Repeat decisions versus display order (23 December follow-up)

The same version won **every fixed-order repeat**, yet swapping the two
versions changed the winner in half the clean comparisons. In all six
switches the judge chose the first slot twice. This includes CWR versus
generic in both cycles of both clean roots, and CWR versus original in
both poem cycles. A mean of 0.5 here conceals opposing decisive votes.

| Root | Same version across cycles at fixed order | Same version across orders within cycle | Both orders pick first | Scalar arm scores unchanged | Persistent scalar ties | Stable strict scalar ranks |
|---|---:|---:|---:|---:|---:|---:|
| Story | 6/6 | 4/6 | 2/6 | 12/12 | 12/12 | 0/12 |
| Poem | 6/6 | 2/6 | 4/6 | 10/12 | 8/12 | 0/12 |
| Excerpt (exception) | 6/6 | 6/6 | 0/6 | 12/12 | 12/12 | 0/12 |

The direct columns compare three pairs × two orders or two cycles, using
36 distinct saved Sol threads and matching source hashes. Scalar counts
cover four instruments × three arms or three contrasts. Only two scores
moved: poem HBQ by 4 points and poem preservation by 1 (absolute).
Four poem contrasts moved between strict and tied; none reversed strictly.
Preservation hit its maximum 6/6, 5/6 and 6/6 times respectively. No other
scale hit either endpoint. Thus even interior scores can be repeatable
without distinguishing revisions. Require agreement across orders before
counting a direct win; report persistent ties separately from stable ranks.

Reproduce [the counts](repeat-orders.json) from the two hash-pinned private
inputs with `python repeat_orders.py private.json private-admitted-records.json`.
This recount adds no votes. Fixed-order repeats are separate saved judgments,
not deterministic replay, independent roots or agreement between judges.

## Could the rubric detect improvement on the feedback targets?

**No targeted criterion had room to improve.** The CWR feedback named
four criteria per root. The blind judge marked all four YES on each
original in both later cycles. They stayed YES after both kinds of
feedback. This accounts for 48 judgments on the two clean roots and 24
on the exception excerpt. The 72 judgments are repeated observations
of 12 root–criterion combinations, not 72 independent examples.

| Root | CWR targets already YES in both original readings | CWR quotes absent after CWR / generic edit (of two) | Criteria unchanged across all three versions and both readings | Voice scores, original / generic / CWR (cycles 1, 2) |
|---|---:|---:|---:|---|
| Story | 4/4 | 1 / 1 | 178/178 | 4,4 / 4,4 / 4,4 |
| Poem | 4/4 | 2 / 1 | 88/89 | 4,4 / 4,4 / 4,3 |
| Excerpt, exception | 4/4 | 1 / 1 | 168/170 | 4,4 / 4,4 / 4,4 |

Neither of the two quoted strings survived verbatim in the CWR-guided
poem. One survived in the generic revision.
Neither changed a targeted verdict. The only varying question concerned
line breaks: the original received YES then NO, and both revisions received
NO twice. The apparent loss therefore depends on which reading is used.
The preservation judge flagged one **uncertain** voice issue on the
CWR-guided poem in cycle 2 only. No other introduced defect was flagged
in 18 preservation judgments. The maximum voice score was four. Silence
or a maximum score does not establish that the voice was preserved.
The excerpt changes involved applicability or assessability, never a
strict YES/NO reversal.

For revision decisions, distinguish **repair** of a criterion that failed
on the original from **refinement** of one that already passed. The former
has zero eligible feedback targets here. A repeated YES cannot establish
the latter. Retain the original judgments and use a separate question about
the specific change, with both presentation orders, to test refinement.
Exact quote absence is a wording check, not a successful repair.

The [offline criterion probe](../hbq-revision-criterion-probe-v1/README.md)
checks three existing questions on the 36 development drafts and proposes
one replacement per form. Its graded comparison has not run.

[Aggregate](target-changes.json) · run
`python -B target_changes.py private-admitted-records.json`. The analyzer
checks the same ordered 432-request selection, 342 HBQ packets, 18
preservation records, source and feedback hashes, and question coverage
against the [published development files](../cwr-ai-revision-utility-p5-v1/README.md).
A separate recount on a retained byte-identical copy matched target states,
invariance, quote absences, voice scores and defect counts. This is a
post-judgment join, not new blind grading or human feedback.

## First round: was there a failed target to repair?

Cycle 0 covers all twelve development roots. Of 48 intended feedback
targets, **23 had an original judgment with documented tools-off
execution. All 23 were YES.** Only one clean target and one exception
target had that evidence for all three versions. Both stayed YES.
There is no qualified original NO here from which to estimate a repair
rate. Reporting zero percent repaired would misstate the denominator.

| Four roots per form | Targets | Original with tools off | Original + CWR | Original + generic | Both revisions | All three |
|---|---:|---:|---:|---:|---:|---:|
| Story | 16 | 7 | 3 | 2 | 3 | 0 |
| Poem | 15 | 9 | 3 | 1 | 3 | 1 |
| Excerpt, generic execution exception | 17 | 7 | 3 | 2 | 5 | 1 |

Each comparison column requires tools-off evidence for the named versions.
Columns overlap. All nine original/CWR and five original/generic comparisons
were YES/YES. The six clean revision pairs were also YES/YES. In the excerpt
stratum four revision pairs were YES/YES and one point-of-view question
received generic YES and CWR NO. The original's recorded NO lacked tools-off
evidence, so this apparent generic repair does not qualify. The generic
excerpt generation exception is separate from evaluation settings.

**Coverage sensitivity.** Across the 48 original judgments, the 25 with
unproven tool settings contained 24 YES and that one NO. Even if every
unproven original were a failure, at most 15 of 31 clean targets and
10 of 17 excerpt targets could have room for binary repair. Those are
missing-qualification bounds, not imputations. A passing judgment still
allows refinement of the writing. These observations neither establish
that criticisms were unnecessary nor identify a superior editor.

Of 684 planned Sol rubric packets in cycle 0, 307 were admitted with
tools off documented and 374 admitted without that proof. Two rejected
packets and one unadmitted no-resend packet were outside the target
questions. All 144 target slots have saved judgments; only 63 have
tools-off evidence. No partial bank was scored. Do not add the later
cycles to these counts: they repeat three of these roots.

The [aggregate](cycle-zero.json) records YES/NO patterns separately by
three-bit qualification mask (original, generic, CWR; 1 means documented).
Run `python -B cycle_zero.py OWNER_ROOT DISPOSITIONS_JSON` with the
retained P5 owner directory and Sol disposition ledger. The analyzer
matches the frozen design to feedback IDs, checks source hashes against
the public texts, and joins manifest requests to three pinned admission
reports and their records. A separate design-first lookup on retained
copies reproduced every qualification pattern and pair count. This
checks saved evidence, not native execution or human benefit.

## How much of the planned Sol comparison survives?

Only six of 18 root–cycle sets have every planned judgment admitted
with documented tools-off execution. These are precisely the later
readings of the story, poem and exception excerpt above. In cycle 0
eight sets are complete but mix execution qualifications. All four
excerpt sets lack at least one admission. This is why the first round
cannot simply be added to the later-cycle comparison.

| Sol instrument | Planned requests | Admitted, tools off | Admitted, tools unproven | Rejected | Other unadmitted |
|---|---:|---:|---:|---:|---:|
| HBQ packets | 1,026 | 649 | 374 | 2 | 1 |
| Holistic | 54 | 36 | 18 | 0 | 0 |
| Compact | 54 | 32 | 19 | 3 | 0 |
| Preservation | 54 | 36 | 18 | 0 | 0 |
| Direct, both orders | 108 | 62 | 46 | 0 | 0 |
| Total | 1,296 | 815 | 475 | 5 | 1 |

The 7,866 planned HBQ question slots split into 4,998 with tools off,
2,844 with tools unproven, 16 rejected and eight otherwise unadmitted.
Of 54 banks, 18 have tools off throughout, 34 mix qualifications and
two are incomplete. None of the six unadmitted requests was retried
for this analysis. All 1,296 reservations remain no-resend. The plan has
864 distinct prompt hashes; shared bytes do not erase scheduled repeats.

### Same version and question across all three cycles

Each comparison below is one question on one version of the same root,
with all three packets admitted under documented tools-off execution.
Versions include the original and both revisions. The matching checks
source, context, prompt, compiled bank, schema and packet order. Counts
are clustered within a single root per form.

| Root | Matched / planned | YES throughout | NO throughout | Inapplicable throughout | Changed | Mixed qualification / incomplete |
|---|---:|---:|---:|---:|---:|---:|
| Story | 188/534 | 177 | 0 | 11 | 0 | 346 / 0 |
| Poem | 161/267 | 131 | 1 | 28 | 1 | 106 / 0 |
| Excerpt, exception | 244/510 | 224 | 3 | 14 | 3 | 258 / 8 |

Across the clean roots, 348/349 matched states recurred, but **308 were
repeated YES and 39 repeated inapplicability**. Only two comparisons ever
had a NO: one repeated it three times and one changed from YES to NO in
the last cycle. In the exception excerpt the three changes all involved
applicability. This is sparse evidence about recurring criticism. Neither
partial banks nor high state agreement establish reliable ranking or repair.

Run `python -B sol_census.py OWNER_ROOT DISPOSITIONS_JSON` with the same
inputs as the first-round analysis. The [aggregate](sol-census.json)
retains counts by form, cycle and instrument. The census joins exact
planned requests to the disposition ledger and 1,290 distinct admitted
thread IDs, checking published source hashes for each displayed version.
A second join by prompt hash and question ID on retained copies reproduced
the three-cycle table. This reconciles saved Sol records only; it neither
replays native admissions nor measures physical contacts or Grok coverage.

## Evidence and limits

This analysis reused the independently checked cached projection. It made zero native-admission, compiler/scorer, provider or human-target calls and added no votes. Original request identities, missing cells and historical qualifications are preserved. Native evidence supports the recorded local tools-off checks; backend identity, exact physical-contact cardinality and equal hidden compute are not independently established.

There is one root per form, shared generation/feedback ancestry and only two qualified later cycles. No confidence intervals, population inference, fitted weights or causal claim are supplied. The original full-program qualification remains unmet. Canonical scoring defaults and candidate promotion are unchanged.

`aggregate.json` contains the saved aggregate without source texts, individual responses, human labels or account details. Private input/projection records retain the underlying provenance. Commitments:

| Item | SHA-256 |
|---|---|
| Frozen evaluation manifest | `2bfa2df083cf3d39ccadac4a236665f10de62d73b3b72c541dee064b057f4ec7` |
| Selected ordered request-SHA list | `485003577f923f57df0f4c11ec95e9020a84bdf8a59c10b5ebf6036c9f33d67f` |
| Analysis source | `4dacaec4e9b73d931d721d40872900de3ec569a3f55a39c81d7ff58ed481f7ac` |
| Aggregate | `819aa397326864c51d9eade4dd13a7e5748a286391c71a4a0edc94a9c584adb5` |
