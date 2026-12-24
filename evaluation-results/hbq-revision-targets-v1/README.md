# Did each edit improve the issue its critic raised?

**Neither feedback method showed a reliable advantage.** On the eight
clean drafts, both edits consistently improved 13 of 31 proposed issues,
neither did on 13, and only one edit did on five. The edit responding
to its own critic was that sole improver twice for CWR and twice for
generic feedback. The generic edit alone also improved one CWR target.

| Drafts | CWR issues: own / other / both / neither | Generic issues: own / other / both / neither | Specificity CWR / generic | Difference [omit one draft] |
|---|---:|---:|---:|---:|
| Stories | 2 / 0 / 4 / 2 | 1 / 0 / 5 / 2 | .250 / .125 | +.125 [0, .167] |
| Poems | 0 / 1 / 2 / 4 | 1 / 0 / 2 / 5 | −.250 / .125 | −.375 [−.500, 0] |
| **Clean** | **2 / 1 / 6 / 6** | **2 / 0 / 7 / 7** | **0 / .125** | **−.125 [−.214, .071]** |
| Excerpts, exception | 4 / 0 / 3 / 1 | 3 / 0 / 3 / 2 | .500 / .375 | +.125 [0, .167] |
| All | 6 / 1 / 9 / 7 | 5 / 0 / 10 / 9 | .167 / .208 | −.042 [−.091, .091] |

Own and other mean **only** that edit was rated better in both orders.
Neither includes order-sensitive gains. Specificity is the mean across
drafts of (own only − other only) / proposed issues. It is not a pooled
issue fraction: one poem has a single CWR issue. Omission ranges are
sensitivity checks, not confidence intervals.

| Drafts | Original opportunity / already works / changed | Own label changed / other label changed | Repeatedly worse, own / other |
|---|---:|---:|---:|
| Stories (16 issues) | 10 / 4 / 2 | 1 / 2 | 0 / 1 |
| Poems (15) | 4 / 8 / 3 | 3 / 2 | 4 / 0 |
| Clean (31) | 14 / 12 / 5 | 4 / 4 | 4 / 1 |
| Excerpts, exception (16) | 12 / 2 / 2 | 1 / 1 | 0 / 0 |
| All (47) | 26 / 14 / 7 | 5 / 5 | 4 / 1 |

All four repeated worsenings on an edit's own targets were generic
poetry cases. CWR poem edits improved two of their seven proposed issues
in both orders, but the generic edits also improved those two. In the
[blind overall comparison](../hbq-revision-triples-v1/README.md) no CWR
poem edit improved over its original on any reading. A favorable local
assessment need not imply a better poem. Ten quoted passages appeared in
both critiques; these 47 questions are not independent literary problems.

Local replay verified 24 distinct sessions, all 94 issue presentations
and the saved response bindings. No unclear ratings or missing issues.
An independent reconstruction of question ownership and paired outcomes
matched all five groups. Run `python -B analyze.py result.json` in this
source directory to recount [the projected ratings](result.json).
This is sensitivity to a swap across separate sessions, not an isolated
position effect or a human assessment.

## Does changing the quotation predict improvement?

**Do not treat a rewritten quotation as proof that the editor fixed
the issue.** Of 31 proposals on the eight clean drafts, both edits
changed the exact quote on 14 and neither did on six. On the remaining
11, only the edit responding to that critic changed the quotation.
Those 11 let us compare changing and retaining the same wording on
the same proposed issue. The rest of each edit could also differ.

| Only one edit changed the wording | Issues | Changing edit: better / level / worse / mixed | Retaining edit: better / level / worse / mixed |
|---|---:|---:|---:|
| Stories (one draft) | 4 | 2 / 1 / 0 / 1 | 0 / 2 / 1 / 1 |
| Poems (four drafts) | 7 | 0 / 2 / 4 / 1 | 0 / 7 / 0 / 0 |

Better, level and worse require agreement in both display orders.
Mixed means the rating changed with order. The difference in consistent
gain rates was +.100 weighting the five contributing drafts equally,
and 0 to +.125 omitting each in turn. Both gains came from one story.
Conversely, where neither changed the quote, the responding edit still
improved all six issues in both orders. An editor can address an issue
elsewhere in the draft.

For example, one edit replaced the period after “a window shines” with
a comma and continued the sentence. Looking for the same consecutive
case-folded words instead of the exact string moves that case to
neither changed. The six remaining poetry cases had three consistent
worsenings, two level judgments and one mixed result for the changing
edit. All six retaining edits were level. This comparison cannot
attribute harm to a punctuation mark or isolate the effect of editing
one line. The judge saw each suggestion; the proposals and passages
overlap. No human preference or fixed-order repeat is measured here.

Run [quote_change.py](quote_change.py) with Python from this directory.
It joins the [earlier wording check](../cwr-p5-quote-followthrough-20261216/README.md)
to the order-swapped judgments by reconstructing the original prompts.
The [counts](quote-change.json) use one row per issue, not per distinct
string. A quote counts as changed if absent anywhere in the edit.
The excerpt exception is separate. An independent recount from the
published edits and both display positions verified the clean counts.

## Should a positive citation stop a proposed edit?

**Use it as a reason to inspect, not a veto.** Across eight clean
drafts, 11 of 31 proposals overlapped a YES citation from an original
assessment with recorded tools-off execution. Rejecting those proposals
would screen out three of four consistent local harms, but also six of
17 consistent gains. Including all admitted assessments flags six more
proposals and catches no additional harm.

| Tools-off evidence | Suggestions | Better / level / worse / mixed for the responding edit |
|---|---:|---:|
| Story, link | 6 | 4 / 2 / 0 / 0 |
| Story, no link found | 10 | 8 / 1 / 0 / 1 |
| Poem, link | 5 | 2 / 0 / 3 / 0 |
| Poem, no link found | 10 | 3 / 3 / 1 / 3 |

Score each retained proposal +1 for better in both orders, −1 for
worse in both, otherwise zero. Divide by all proposals on the draft,
then average drafts equally. The random comparator excludes the same
number per draft, averaging over every possible selection.

| Evidence included | Flagged | Keep all | Exclude linked | Random exclusion | Exclude linked minus random [omit one draft] |
|---|---:|---:|---:|---:|---:|
| Tools-off records | 11 | .406 | .323 | .234 | +.089 [.054, .119] |
| All admitted | 17 | .406 | .188 | .195 | −.008 [−.045, .027] |

On poems alone, excluding linked proposals scored .146 using tools-off
records but −.063 with all admissions, versus .063 keeping all.
Tools-off records cover just 443/1,068 original questions. Of 396 YES
judgments, 558 evidence entries located uniquely in the draft and 101
did not. All admissions give 959 YES, 1,356 located entries and 258
others. The subsets overlap. Missing evidence does not show an edit
is safe. Omission ranges are descriptive, not confidence intervals.

This post-hoc analogue of [shared passages](../../docs/judging.md#what-else-might-an-edit-affect)
compares an issue quote from a separate critique, **not** a NO from
the same reading, with any unique literal YES quote in the original
draft. Require at least half the union in shared UTF-8 bytes. A YES
does not necessarily endorse the quoted wording. Only the original
draft is searched, without title or context. No filtered revision was
made; the observed edits address multiple proposals. These are model
assessments, not evidence of causal effects or human utility.

Run [positive_links.py](positive_links.py) with the two private
[cycle-zero inputs](../hbq-revision-utility-later-cycles-v1/README.md)
for the [aggregate](positive-links.json). A separate byte-mask recount
with exhaustive within-draft selections verified both overall comparisons.

## Frozen question-specific diagnostic

Unlike the [blind overall comparison](../hbq-revision-triples-v1/README.md),
this evaluation exposes the original quotation and issue focus from each
critique. It hides the source arm, rubric identifiers and feedback bodies.
The editor saw the feedback body, not this metadata. Similar suggestions
can recur across arms. The questions can cue the judge to the edit;
this is a measure of target follow-through, not overall quality.

Use all 47 proposals (23 CWR, 24 generic) for the same 12 published AI
development drafts. Keep excerpts separate: the generic batch has the
[recorded exception](../cwr-ai-revision-utility-p5-v1/README.md).
Each request contains the brief, original, both edits and all three or
four proposals for that draft, ordered by hash of quote and focus.
Swap X/Y in a second session without changing question order. Counterbalance
the first arm within each form. These are order checks, not same-order
repeats. Do not use labels or outputs from the overall comparison.

[Design](design.py), SHA-256 of canonical plan:
`c3482be2766d3f3bc2b79f1bbcdde8a144c3e6da31f7b00197de5556ee6277be`. Run `python -B design.py`.
Use current ChatGPT GPT-6.1 Sol high, tools off, with no extra sampler
controls. Require 24 distinct locally verified sessions, exact prompts,
complete ordered question numbers and nonempty reasons. No retry, no
imputation or partial-panel decision. Do not open held-back drafts.

Primary: for each source arm count issues rated better than original in
**both** orders by its own edit only, other edit only, both or neither.
Keep any unclear edit comparison separate. For each clean root compute
the own-only minus other-only share for each source arm over all that
arm's proposed issues. Compare the two shares with equal root weights,
reporting omission of each root. This compares specificity of response,
not the inherent value of different issues. Report by form, clean and
full sets. Also show original opportunity versus already-works agreement,
edit label stability and repeated worsening. New defects outside a target
and preservation of voice belong to the separate overall diagnostic.
No human validation, preference claim or promotion follows.
