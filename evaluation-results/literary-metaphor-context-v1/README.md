# Does context make a literary metaphor more meaningful?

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
