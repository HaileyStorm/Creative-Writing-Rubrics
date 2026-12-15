# Plot-preference pilot: frozen input and comparison design

Purpose: test whether the existing `default.coarse_outline` bundle usefully
orders complete plot outlines against an author's previously collected human
comparisons, including an actual direct pairwise comparator and a length
baseline. This is a bounded plot-planning benchmark, not a test of finished
stories, revision utility, literary quality in general, or an independently
validated product improvement. The available human judgment is not assumed
to be an expert panel or a consensus.

Source: the author-released `story_annotation_v2.json`, exact SHA-256
`8a020de41333ebc73ad1639329a348be96c8eb227d66944c94d64330535315fe`.
The author's public documentation says it includes pairs of plots for the
same premise and records one reviewer comparison along several dimensions.
The original source material and individual responses remain private. Its
code repository's Apache license does not itself establish all underlying
text rights or authorize redistribution; publication will contain only
aggregate findings and methods. Prior/model-training exposure and semantic
or historical overlap are unknown.

Selection is fixed without decoding any human response fields: require one
nonempty string premise, two nonempty string plans each of 350–850 whitespace
words, and unique integer record ID. Sort eligible source records by SHA-256
of UTF-8 `cwr-doc-plot-pilot-20261215` followed by NUL and decimal ID. Take
the first 16 while retaining at most one normalized premise and no reused
normalized plan text. Normalize for that exclusion only via NFKC, Unicode
casefold and whitespace collapse; preserve the decoded original text without trimming or normalization.
Duplicate eligible record IDs, ambiguous hashes, or insufficient cases stop
selection. A known exact previous-dispatch match must not be resent; record
it and stop rather than replacing it after any reference or output is read.
This selection is not a proof of global unusedness or independent raters.

Each outline is judged once using the unmodified CWR coarse-outline bundle,
with the original premise supplied as context and explicit artifact type
`outline`, complete outline scope. Preserve normal coverage and gate states;
only comparable eligible scores enter the primary comparison. Use the same
model/account, Sol/high, tools-off and no-resend contract as the ongoing
program. For each matched pair, obtain direct answers to the source's Q1
(overall interestingness) in both presentation orders using the original
four-choice concepts: first plot, second plot, both good, both bad. Reverse
the second answer to source order. Same strict choice in both orders is a
strict direct preference; both-good/both-bad selections are recorded as
humanly meaningful ties but retained separately; conflicting strict choices
or a strict/tie discrepancy are classified discordant, not forced into a
winner. Invalid, failed or absent results remain missing and are not resent.
The simple baseline favors the longer outline (exact word count ties remain
ties). The direct judge sees the same premise and two plans; the CWR judge
sees one plan and the same premise. These are different methods and costs.

Primary reference is the source's single Q1 comparison for each pair. The
source labels `both good` and `both bad` remain separately counted; for
pair-order agreement both are human ties and excluded from strict-reference
accuracy. Any other/invalid value is missing, not an inferred preference.
Report each method on its own available pairs and on the common admissible
strict-reference subset: agree, tie, opposite, discordant/missing, half-credit
for a model tie, and exact pair denominators. Describe all cases including
noncomparable CWR scores and direct order discordance; never silently remove
a failed arm. Report score endpoints on admitted CWR outlines, direct
choice/discordance counts, and simple pair-level uncertainty with a clear
warning about repeated reviewers and shared generation method. Q5 (characters
or events the reader identifies with/cares for) is a secondary construct and
may be compared with the CWR character-arc domain only with applicability,
coverage and that construct mismatch disclosed. A 16-pair feasibility pilot
is not independent-source confirmation, even if it appears favorable; no
candidate promotion follows.

Freeze the exact CWR bundle/runtime, rendered prompts, direct schema, selected
inputs, original response-order mapping and run/no-resend policy before any
model output or selected human response is interpreted. Save and verify the
complete output/receipt freeze before projecting selected Q1/Q5 responses.
This file and selection are preparation only; no requests have been launched,
and an exact semantic/historical attempt check and ordinary native runtime
preflight remain necessary before dispatch. Do not release or alter any old
request, hold, reservation or paused predecessor.
