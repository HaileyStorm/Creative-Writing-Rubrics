# Does context make a literary metaphor more meaningful?

The [follow-up protocol](PROTOCOL.md) compares repeated direct ratings
with four checks for a meaningful interpretation. The [analysis](compare.py)
requires a full projection after separate verification of all native
receipts. The lexical results below are not results of that experiment.

Run `python -B compare.py FILE.xlsx PROJECTION.json PROJECTION_SHA256`.
The private projection binds the plan and terminal hashes and supplies
one row per scheduled prompt in order: slot, prompt SHA-256 and result
without the rationale. A digest alone does not authenticate execution.
The analysis joins expressions by text across the two source tables.
Absolute errors and drift use rating points. Rank reversals and ties
cover all 231 pairs; right and wrong require a strict reader difference.
For the four checks, yes counts are indexed by pass then condition
(alone, context), repeat changes by condition, gains and losses by pass.

## Development results

Mean meaningfulness increased for **19 of 22** metaphors, stayed the
same for one and fell for two. Average change was +0.897 points
[+0.497, +1.146] on the 1–5 scale. Predicting no change had mean absolute
error 0.945 [0.526, 1.219]. Neither condition had any exact or near
endpoint means. The question for a context-aware judge is which
expressions gain more, beyond simply predicting improvement everywhere.

| Predictor of larger gain | Correct / tied / reversed | Credit [95% range] |
|---|---:|---:|
| More repetitions | 57 / 168 / 2 | .621 [.500, .709] |
| Longer context | 119 / 5 / 103 | .535 [.352, .731] |
| Shorter words | 107 / 3 / 117 | .478 [.321, .603] |
| Constant | 0 / 227 / 0 | .500 [.500, .500] |

Four of 231 pairs tied on human gain. **All repetition signal came from
three passages by one author.** In a post-hoc check restricted to 43
strict same-author pairs, recurrence got 15 right, tied 26 and reversed
two. Remove that author and it ties every pair. Do not interpret .621
as a transferable gain or recommend repeating words as a revision.
These data cannot distinguish author, genre and passage effects reliably.

Run `python -B analyze.py FILE.xlsx` with NumPy to regenerate the
[development aggregate](development.json). The script checks the
frozen manifest and selects development targets before converting the
two score cells. No reserve scores were analyzed.

## Frozen development comparison

[Bambini, Resta & Grimaldi (2014)](https://doi.org/10.1371/journal.pone.0105634)
tested Italian literary metaphors alone and within poetry or prose.
Readers judged the target expression, not the passage, on a 1–5 scale.
The [supplement](https://doi.org/10.1371/journal.pone.0105634.s001)
has 115 isolated expressions and 65 with an introduction and context.
The target here is **change in mean meaningfulness** (Table S1 AH minus T).
This is a contrast of group means, not individual change, aesthetic quality,
vividness, or the image's contribution to the work. Published study-level
findings are available. No claim of ignorance of the literature.

All 65 Table S2 targets join uniquely by exact expression and author to
S1. One S2 source title extends the S1 title after a hyphen. Each expression
matches exactly once as three consecutive letter tokens in the passage;
a raw case-insensitive substring check misses 17. Preserve the Italian,
including punctuation. No translations, sources, authors or ratings as
prediction features.

The [input manifest](manifest.json) binds the two partitions before
reading numeric scores for analysis. Workbook XML, headers, occupancy
and text were inspected for structure. Sort distinct S2 author strings
by SHA-256 of UTF-8 `CWR-it-v1:` plus author. Reserve the first five
authors (43 items); use the other six (22 items) for development only.
Keep reserve scores closed pending a separate prospective design and
prediction freeze. This split does not certify prior non-exposure elsewhere.

Compare higher predicted gain for **more context words**, **shorter mean
word length**, and **more repetitions of the first or last target word**.
Use case-folded letter tokens in introduction plus passage with the one
target span removed; no stemming. Constant no-change ties every pair.
Report correct / tied / reversed on strict human gain pairs, half credit
for a prediction tie, and all human ties. Use exact printed decimal means
rounded to two decimals before subtraction to avoid spreadsheet residue.
Report direction counts, mean change, no-change MAE, exact floor/ceiling
and within 10% of either endpoint for both means. Give 4,000 paired
author-cluster bootstrap percentile intervals (seed 105634, resample six
authors with replacement, retain all their items with multiplicity).
Six authors and missing reader-level data limit inference. These are
deterministic controls without independent repeat grades; no CWR or
model comparison, selection or promotion from this analysis.

From this directory run `python -B prepare.py FILE.xlsx` with the original
supplement. Compare the output to the manifest. No text or item ratings
are redistributed.
