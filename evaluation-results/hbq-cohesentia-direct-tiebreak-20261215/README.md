# Direct-first coherence tie-break: prospective same-source study

This study tests a candidate selected from earlier, already examined results.
The candidate uses a direct coherence rating as the primary ordering and the
existing seven-question CWR confidence projection only to break an exact
direct-score tie. It needs both judgments; it is not a single calibrated score
or a change to the canonical rubric.

In retrospective exploration, this tie-break raised direct ordering credit
from 0.9141 to 0.9153 on CoheSentia, 0.7890 to 0.8433 on Plot-guided, 0.7889
to 0.8000 on Next Chapter crowd and 0.7639 to 0.7722 on Next Chapter in-house.
The last two numbers weight contexts equally. These are post-hoc results on
dependent pairs, with different references and direct-score scales. The rule
does not change any strict direct ordering. On Plot-guided, the 255 direct-tied
strict pairs became 150 correct, 72 opposite and 33 still tied. See the
[exploratory aggregate](exploration/aggregate-v1.json) and independently
computed [tie recount](exploration/recount-v1.json); neither is a prospective
test or proof of improved general writing assessment.

The [pre-reference protocol](PROTOCOL.md) fixes a follow-up on 32 hash-selected
new records from the author-published CoheSentia training split, comparing
the candidate with direct, CWR and a direct-then-word-count control. The
[clarification](AMENDMENT.md), fixed before inspecting any new model outputs
or selected human references, makes the word-count tie-break longer-first.
The planned screen requires at least 24 common cases and 100 human-strict
pairs, an advantage of at least 0.02 over direct, and performance no worse
than direct-then-word. The screen is developmental, not a promotion rule.

The selected input manifest has SHA-256
`5b199d709fbeb89455f88ca84a2c7ea656875367358c8e52fef04bb61313ede9`;
the frozen 64-request plan has SHA-256
`24bee391a135469e02d480e3bf352ca9183fb5fe59e7d8798501c23e779d35b9`.
The serial grading run completed; its [prospective result](prospective/README.md) did not meet the predeclared primary screen.
Predictions were saved and their native receipts replayed before selected
human references were decoded. The source contains a nonstandard `NaN` token;
any nonfinite selected reference will be treated as missing or invalid.
Individual source texts, model responses and reader records remain local.

This is a same-source follow-up after a test-split analysis, with potentially
shared raters, publicly available data and unknown historical or model-training
exposure. It is not independent-source confirmation or evidence about general
literary quality. The source repository does not provide a verified dataset
license; this publication includes only the protocol, analysis code and aggregate statistics.
