# Revision feedback: exact quoted-text changes

On 12 previously generated development roots, the two revision arms more often changed the exact wording quoted in their own feedback than wording quoted only in the other arm's feedback. This is a post-hoc check of textual change, not a judgment that an edit fixed the issue or improved the writing.

The original experiment generated one revision from CWR-based feedback and one from strong generic feedback for each root. Each feedback identified up to three verbatim passages from the original. The editors received the feedback text without explicit condition labels. There were four stories, four bounded excerpts and four poems; the original sources and development revisions are AI-generated. See the [original study](../cwr-ai-revision-utility-p5-v1/README.md) for the generation protocol and the documented generic-excerpt execution exception.

For each feedback arm, this analysis deduplicates its exact quoted strings within a root and asks whether each string is absent anywhere in each resulting revision. The same quote may appear in both feedbacks; ten exact strings were shared in the 12-root set. An “exclusive” quote below means its exact string was not listed in the other feedback, not that the feedbacks concerned unrelated content: different quotes may overlap or describe the same issue.

| Passages selected by | Distinct quoted strings | Absent from CWR revision | Absent from generic revision |
| --- | ---: | ---: | ---: |
| CWR feedback | 23 | 17 | 9 |
| Generic feedback | 24 | 9 | 17 |
| CWR feedback, exact-string exclusive | 13 | 10 | 2 |
| Generic feedback, exact-string exclusive | 14 | 2 | 10 |

For each quote set, the matching arm had a greater fraction of absent quotes in seven roots and the same fraction in five; neither set had a root where the other arm changed more. Quotes within a root are dependent. Excluding all four excerpts with the documented generic-arm execution exception leaves eight clean-execution roots: for CWR feedback, 12/15 quoted strings were absent from CWR revisions versus 7/15 from generic revisions; for generic feedback, 13/16 were absent from generic revisions versus 7/16 from CWR revisions. Seven exact strings were shared across feedback arms in this subset. Counts for exclusive strings and root comparisons are in the [aggregate](aggregate.json).

The analysis binds the saved original, feedback, revision and summary files by hash and checks their root, form, source-text and feedback-body links. A separate direct recount reproduced the displayed counts. Run `python analyze.py --source ../cwr-ai-revision-utility-p5-v1` from this directory to reproduce the aggregate; it reads the existing development text locally but emits counts only. The inputs were already public in the original study. This calculation does not replay native journals or verify provider identity.

Exact substring absence can result from a punctuation or wording change, deletion, or moving and modifying a passage. It cannot determine whether the requested issue was addressed, whether the passage improved, whether voice was preserved, or whether one feedback method produces better revisions. The two sets of feedback can overlap semantically; quote lengths and edit sizes differ, and roots, quotes and model family are not independent population samples. The excerpt exception is confounded with form. These results are not human validation, an independent confirmation, or a reason to promote a rubric change. No new provider call or human rating was made.
