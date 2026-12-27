# Does varying the number of assessed answers help?

Retrospective diagnostic on opened PsychDepth 51 and Dryad DEV30 only.
The pooled projection has already been examined on both. No new grades,
reader labels, held-out analysis, calibration fit or candidate search.

Compare the pooled YES fraction on the existing twelve [facet questions](README.md)
with the same numerator divided by twelve. This is an ablation of
the denominator, not a proposal to score inapplicability as failure.
Include assessed count alone (higher first), balanced facets, full CWR,
word count and constant. On PsychDepth include effect, adapted PDS and
the two historical three-persona means. Require the original pinned
inputs and complete alignment within the previously selected panels.
Count pairs in which dividing by assessed count introduces a strict
order, suppresses one or reverses it. Decompose the credit difference
with unchanged overall denominators. Count cases, exact and outer 10%
endpoints on theoretical scales, distinct values and ties. Do not
assign endpoints to unbounded counts or a constant control.

Use each panel's previous reference without comparing absolute scores
across sources. PsychDepth: for each reader within premise give 1 for
agreement, 0 for opposition and half for a tie by either party; average
equally over pairs in each premise, readers and premises. Draw ten
premises and five readers with replacement, crossing those samples.
Dryad: use each pooled writing and enjoyment mean separately; weight
all story pairs equally, same tie convention. Draw 30 stories with
replacement and multiply paired multiplicities, excluding self-pairs.
Use 10,000 shared draws at seed 20261223 per panel for pointwise 95%
percentile intervals on credit and pooled-minus-comparator differences.
These are conditional on observed coverage, including the Dryad means.

Report repeats on their actual cohort only. No confirmation or default
change. A positive point estimate with a range spanning losses cannot
justify choosing a denominator.
