# Revision criteria: can a question distinguish refinement from a pass?

**Historical baseline and offline preparation only.** On 12 AI-written
development roots, each of three selected questions returned YES for
every original and both revisions in its form. Of 36 first readings,
15 have documented tools-off execution. All 18 later judgments on the
three repeated roots have that documentation and also returned YES.
These are 54 observations, not 54 independent works. No new grade was
collected. There are no human outcomes or promotion claims.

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
distinct positions and identical bytes. No backend, attempt or capacity is
allocated. The 576-slot two-endpoint design has not run. No held-back
drafts were used. The controller wrote the proposals offline; no separate
proposal-generation or grading calls were made.

As a cue check, count roots where a focus contains a letter sequence
(case-folded word) absent from the original but present in only one
revision. The brief and visible arms each had three generic-only hits
and no CWR-only hits across 12 roots. This includes ordinary function
words; the brief is already present in all arms. This narrow check does
not establish blindness, semantic neutrality or a quality advantage.

For a future comparison, keep judge, settings and single-draft context
fixed. Contrast offline with static first. Count strict version orders
preserved on both readings, reversals, ties twice, changes of tie status,
score drift, 0/3 endpoints and missing or inapplicable readings separately.
A stable distinction is not necessarily correct. Require the same drafts
and questions within arm across repeats, and compare arms on shared
assessable pairs while reporting all exclusions. Report by form and root;
never infer a better edit from fewer ties. Do not select a rule on the
critique arm or carry these retrospective proposals into protected cohorts.

## Reproduce

From this directory, `python -B prepare.py` prints the aggregate from public
inputs, without saving prompts. The protocol includes the development list;
the loader uses only that list and the three published development files.
`python -B historical.py OWNER_ROOT FROZEN_EVALUATION_ROOT` additionally
requires the retained P5 owner directory and original frozen evaluation
directory. It reads the existing records without replaying native sessions.
Both outputs contain counts and commitments, not drafts or individual grades.
