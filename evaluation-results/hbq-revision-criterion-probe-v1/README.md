# Revision criteria: can a question distinguish refinement from a pass?

**Poetry result: the replacement did not distinguish revisions.** On
four public AI-written poem families, the graded existing question and
its replacement each returned the maximum 24 times out of 24. Adding
a focus from the brief made no difference. Do not advance the replacement
on this evidence.

| Question or focus | Maximum / scored | Stable strict orders | Tied twice | Tie status changed | Reversals | Mean absolute drift |
|---|---:|---:|---:|---:|---:|---:|
| Existing question, graded | 24/24 | 0 | 12 | 0 | 0 | 0 |
| Replacement | 24/24 | 0 | 12 | 0 | 0 | 0 |
| Replacement + brief | 24/24 | 0 | 12 | 0 | 0 | 0 |
| Replacement + visible critique | 21/24 | 1 | 9 | 2 | 0 | .083 |

Sol (GPT-6.1, high) read each of 12 drafts twice per arm. Each family
contributed an original and two edits, giving three dependent pairs.
Across the 96 ratings there were no missing values or zeros; on the
integer 0–3 scale the outer 5% bands equal the endpoints. Drift is in
score points over 12 repeats per arm. The two changes were one tie
broken and one created. No arm consistently distinguished the CWR edit
from the generic edit in any family. The visible critique was informed
by the original and cannot be treated as a blind improvement.

Relative to the graded existing question, the replacement and brief
each gained zero stable orders. Visible critique gained 1/12, with a
descriptive range of 0 to 25 percentage points across all 256 ordered
four-family resamples. This is too small a set for population inference.
No human reference or independent literary quality label is available.

[Aggregate by arm and family](poetry-repeats.json) ·
[Projection](poetry_repeats.py). The first 96 positions of the frozen
288-position schedule ran serially on one endpoint. Each of 48 prompt
hashes occurred twice across 96 distinct recorded sessions. Local receipt
replay checked the chain and all quoted spans. An independent recount
from saved responses reproduced the rank partitions, drift and endpoint
counts. This does not authenticate backend execution. Run
`python -B poetry_repeats.py PRIVATE_REPLAY_JSON` on the retained
four-root projection of `measure.analyze` with the terminal digest.
Raw receipts and private execution details are not distributed.

## Historical binary baseline

On 12 AI-written
development roots, each of three selected questions returned YES for
every original and both revisions in its form. Of 36 first readings,
15 have documented tools-off execution. All 18 later judgments on the
three repeated roots have that documentation and also returned YES.
These are 54 observations, not 54 independent works. No new grade was
collected for that historical recount. There are no human outcomes or promotion claims.

| Form | Existing question | First readings with tools off / total | Proposed replacement for this diagnostic |
|---|---|---:|---|
| Story | Consequential actions followed through | 6/12 | How clearly does a choice change what someone can do next? |
| Excerpt | Meaningful change of scene state | 6/12 | How well can a reader trace a shift in the scene to what a participant learned, inferred or misunderstood? |
| Free verse | Images interact or accrue meaning | 3/12 | How much does a connection between images change the force of a particular detail? |

The [saved baseline](historical.json) checks exact question wording in
the three historical compiled banks, draft hashes, scheduled requests and
admission records. The excerpt's generic revision has a generation exception,
independent of judging settings. Keep it separate. These questions were
selected after the [P5 target analysis](../hbq-revision-utility-later-cycles-v1/README.md#could-the-rubric-detect-improvement-on-the-feedback-targets);
they are not all 48 feedback targets or representative of the full banks.

## Three substitutions, no additional scoring weight

The controller proposed [three questions and counterexamples](proposals.json)
after reviewing the briefs, existing criterion wording and original-draft
feedback. Each substitutes for one question in this experiment only. Do not
add both to a composite: they overlap. A changed option need not become an
action; a local inference need not settle the plot; an image can alter the
meaning of a repeated detail without becoming more vivid. An intentionally
static moment or a poem with one isolated image can make a replacement
inapplicable. A drop in applicability would be a cost, not a gain.

Rejected alternatives: count another YES for figurative language, use
quote disappearance as a repair label, or require escalation in every
form. The first confounds applicability with quality, the second rewards
deletion, and the third penalizes deliberate stillness. No judge was trained.

## Matched comparison prepared for review

Each version receives the same brief, title, context and scale. Four arms
vary what the reader is asked to inspect:

1. **Static:** existing question, now with a graded response. Historical
   binary answers cannot substitute for this control.
2. **Offline:** replacement plus its style counterexample. This changes the
   construct and instructions together, not just the number of score levels.
3. **Brief:** offline plus a literal focus selected from the original brief.
   The field is available before a draft exists, but selection here was
   retrospective. This is not evidence of candidate-blind proposal generation.
4. **Visible critique:** offline plus the first saved CWR feedback focus
   written after seeing the original. The focus stays fixed across versions.
   This can favor the editor who received that feedback. Diagnostic only.

The [preparation](preparation.json) binds 12 roots × 3 versions × 4 arms
× 2 reading positions = 288 slots, 144 distinct prompts. Repeats have
distinct positions and identical bytes. Preparation itself allocates no
capacity. The 576-slot two-endpoint design has not run. No held-back
drafts were used. The controller wrote the proposals offline; no separate
proposal-generation or grading calls were made.

As a cue check, count roots where a focus contains a letter sequence
(case-folded word) absent from the original but present in only one
revision. The brief and visible arms each had three generic-only hits
and no CWR-only hits across 12 roots. This includes ordinary function
words; the brief is already present in all arms. This narrow check does
not establish blindness, semantic neutrality or a quality advantage.

For the comparison, keep judge, settings and single-draft context
fixed. Contrast offline with static first. Count strict version orders
preserved on both readings, reversals, ties twice, changes of tie status,
score drift, 0/3 endpoints and missing or inapplicable readings separately.
A stable distinction is not necessarily correct. Require the same drafts
and questions within arm across repeats, and compare arms on shared
assessable pairs while reporting all exclusions. Report by form and root;
never infer a better edit from fewer ties. Do not select a rule on the
critique arm or carry these retrospective proposals into protected cohorts.

## Reading the offline comparison

Run `python -B check_controls.py` here to exercise the prepared slots
with mechanical fixtures. None of these values is a grade. The constant
maximum control ties every pair twice and earns zero stable strict orders.
The reversal control switches the preferred revision while keeping both
above the original. Other controls check changes to and from ties, absent
observations, invalid evidence and mixed settings.

For an already admitted set, `measure.analyze(records)` takes tuples of
slot, prompt SHA-256, unique observation ID, shared judge-settings SHA-256
and original JSON response text (or `None` for a recorded nonresponse).
Slots are tuples of root, question arm, version and cycle, as returned
by `prepare.inventory()`. The settings commitment must cover the same
endpoint, account, model, sampler and execution policy. The caller must
retain and verify those receipts separately. This calculator checks
consistency with the supplied commitments, not their authenticity. It
cannot establish that two IDs represent independent executions.

The calculator rejects reused IDs, duplicate slots and substituted
prompts. Numeric levels require an exact nonblank quote in that version
and a nonblank reason. Mechanical validation cannot establish that the
quote supports the reason. Invalid responses, recorded nonresponses,
absent slots and the two abstention states remain separate. No class
authorizes a retry. The observations hash commits to the supplied slots,
prompt hashes, hashed IDs, settings and raw response hashes in slot order.

For each root, rank outcomes are ordered original/generic, original/CWR,
generic/CWR. Winners are listed separately in cycle order. Drift is the
sum of absolute changes over drafts with two numeric readings; divide by
`drift_pairs` only when positive. Floor and ceiling count numeric 0s and
3s. Compare strict-order counts on shared assessable pairs only. A zero
delta with zero shared pairs is **undefined as a rate**, not equality.

Bounds give the smallest and largest stable strict counts if every
unscored position could take any level from 0 to 3. All pairs sharing a
draft must use the same assigned level. The difference bounds subtract
opposite endpoints across arms. They describe a hypothetical completion,
not imputation, a claim that inapplicable questions can be answered, or
a confidence interval. An independent enumeration of all 4,096 complete
six-score vectors and their missingness masks matched the bounds on all
15,625 distinct partial or complete vectors.

## Reproduce

From this directory, `python -B prepare.py` prints the aggregate from public
inputs, without saving prompts. The protocol includes the development list;
the loader uses only that list and the three published development files.
`python -B historical.py OWNER_ROOT FROZEN_EVALUATION_ROOT` additionally
requires the retained P5 owner directory and original frozen evaluation
directory. It reads the existing records without replaying native sessions.
Both outputs contain counts and commitments, not drafts or individual grades.
