# SNaC segment coherence: a prospective localization comparison

The seven-question CWR diagnostic identified more of the released marked text
than a direct local-error judge on this small sample, but both scored well below
quoting the whole segment. The planned screen was **insufficient**: only 17 of
24 segments met its minimum of 18 usable cases. The observed CWR score also
fell short of the required advantage over the whole-segment baseline. This does
not support promoting a rubric change.

The source is [SNaC](https://aclanthology.org/2022.emnlp-main.29/), a dataset
of human-annotated coherence errors in generated book and movie summaries. We
reserved 24 distinct summaries and one noninitial segment per summary before
opening those segments' annotation records. Each judge received the segment and
preceding segments, joined with double newlines. That reconstructed separator
is not an authenticated copy of the human interface. Public paper examples had
been seen, their overlap with these selections was not established, and prior
task or model-training exposure is unknown. This is a source-distinct
development comparison of local coherence, not a test of overall literary
quality or guaranteed independent confirmation.

For each segment, one current-account Sol/high call assessed the original
seven CWR comprehensibility questions, and a separate call rated coherence and
quoted local problems directly. The research-only CWR bundle changes its
identity and declares passage scope while retaining those questions, weights
and scoring. All 48 calls completed; their original first-attempt native
receipts and the CWR scores were replayed, then both predictions were frozen
before the selected annotation records were decoded. No earlier held request
was retried.

The primary outcome is equal-segment **character-overlap F1 against released
coherence marks**, not F1 against every true writing error. It unions uniquely
located marked spans and each method's uniquely located quotations; a method
with no usable quote gets zero. The same 17 segments are used for all three
methods. Five had no relevant released mark and two had a missing or ambiguous
relevant human span, so all seven were excluded from this localization
outcome. Unmarked text is not proved correct. Percentages below are macro means
across the eligible segments; “precision” and “recall” refer only to overlap
with the released marks.

| Method | Mark-overlap precision | Mark-overlap recall | Mark-overlap F1 | Eligible segments with a usable quote |
| --- | ---: | ---: | ---: | ---: |
| CWR NO-verdict quotations | 0.243 | 0.267 | 0.227 | 7 / 17 |
| Direct judge quotations | 0.179 | 0.198 | 0.154 | 11 / 17 |
| Whole-segment quotation | 0.406 | 1.000 | 0.535 | 17 / 17 |

CWR minus direct was +0.074 F1, with a paired 10,000-draw segment-bootstrap
interval of −0.021 to +0.185; CWR minus the whole segment was −0.308
[−0.491, −0.094]. These intervals are conditional on this selection and the
released marks, not reader or population uncertainty. The average marked
fraction of an eligible segment was 0.406, which helps explain why the trivial
whole-segment baseline is strong. Across all 24 segments, CWR supplied 23 NO
quotations, of which 20 occurred uniquely in the target and three did not;
all 23 direct quotations occurred uniquely. Quotations are not automatically
verified as semantically correct explanations.

For a secondary marked/unmarked classification against source records, 19 of
24 segments had at least one relevant mark. CWR matched the marked/unmarked
status on 11/24, direct on 10/24, and an always-marked control on 19/24; neither
model abstained. A sensitivity using only records with released `votes >= 2`
left six eligible localization segments: F1 was 0.124 for CWR, 0.247 for
direct and 0.313 for the whole segment. The precise meaning and independence
of those vote counts are not established; this tiny sensitivity is descriptive.

The [frozen protocol](PROTOCOL.md), [aggregate](analysis-v1.json) and separate
[interval recount](recount-v1.json) report the comparison and missingness. The
recount independently recomputes the primary and vote-threshold F1 and class
counts using merged intervals; it does not replay provider receipts or verify
the bootstrap. The original analysis and recount scripts are included. To
reproduce privately, place the retained prediction and reference files and
`reserved-v1` segment files beside the scripts, run `analyze.py` with the input
SHA-256 values in the aggregate, then run `recount.py` in a fresh copy; both
use create-only outputs. Individual source text, quotations, judgments and
reader records remain private. The source paper identifies the dataset license
as CC BY-SA 4.0, which does not itself settle all underlying work rights.

## Post-hoc combination of quotations

Using the same 17 eligible segments, we combined the exact, uniquely locatable
CWR and direct-judge quotation spans by union. Mean mark-overlap precision /
recall / F1 was **0.194 / 0.284 / 0.207**, compared with **0.243 / 0.267 /
0.227** for CWR alone and **0.179 / 0.198 / 0.154** for direct alone. The
intersection scored 0.228 / 0.181 / 0.174. The unchanged whole-segment
baseline scored 0.406 / 1.000 / 0.535. Union improved F1 over CWR in one
segment, tied in 14 and worsened it in two; its mean difference was −0.0205
with a descriptive segment-bootstrap range of −0.1022 to +0.0407. Against
whole-segment it was −0.3284 [−0.4802, −0.1777].

This is a post-hoc exploration on the already opened reference marks, not
an independent test or a new judgment. It uses two model calls rather than
one, and combining the existing outputs is not evidence that the marks or
quotations explain the true error. With only 17 selected eligible segments,
reused readers and unknown vote semantics, the result does not establish
population performance. It does not meet the earlier practical screen or
support a scoring change. [Aggregate](quote-combination-v1.json); run
`python -B analyze_quote_combination.py --study-root <private-study-root>
--output <new-file.json>` to reproduce from the retained, hash-pinned inputs.
The published aggregate contains no story text, quotations or individual
ratings.
