# Can other readers identify a revision someone would rather share?

## Frozen development comparison

Use [Hsu et al.'s Visual Story Post-Editing study](https://aclanthology.org/P19-1658/)
and its [evaluation CSVs](https://github.com/tingyaohsu/VIST-Edit/tree/5cf8c18e30ceda91b6d6bea32eb24a17744a642f/Human_eval).
The paper reports five MTurk ratings per version on six 1–5 scales.
Only the original machine draft and human-edit condition are in scope.
No assumption about which of the five available edits was rated. We do
not distribute text, photos, identifiers or raw ratings. Published
aggregate trends (including the higher human-edit means) were known
when choosing this comparison.

The [split](design.py) uses the five photo IDs in each story ID. Join all
sequences sharing any photo transitively, across both generators. Some
album IDs appear rounded in scientific notation; they are not reliable
group keys. Hash-sort the 110 components and take the first 55 for
development (48 AREL and 101 GLAC cases); keep the other 55 (49 and
101) for a separate decision. This excludes shared photo IDs across
splits, not necessarily related albums, workers or prior exposure.
CSV structure and team, story, album and rater membership were inspected
before analysis; no item ratings were used in the split.

**Target.** Compare each common reader's willingness-to-share ratings
for edit and draft. This derives a direction from separate scores, not
a forced choice or observed sharing. Keep equal ratings as a separate
outcome. For each strict direction, remove the reader from both panels.
Predict the edit if the remaining four readers per side score it higher:

- Primary craft proxy: unweighted mean of focus, coherence and detail.
- Direct comparator: other readers' willingness to share.
- Each craft component, perceived human authorship and visual grounding
  separately. Also compare always favoring the edit and always tying.
- On common support, compare craft and direct using only the other
  readers who saw both versions, versus all four per side. No imputation.

Pool strict reader-case slots, with half credit for prediction ties.
Report all denominators, correct, wrong, tied, per-generator results,
raw endpoints, paired differences and 4,000 paired photo-component
bootstrap draws (seed 1658), plus leave-one-focal-reader-out sensitivity.
Resampling components does not capture all reader dependence. No repeated
grading is available. Check whether the craft proxy beats direct and
always-edit with both lower 95% percentiles above zero and positive gaps
for each generator before considering confirmation. No automatic
unblinding. These are human scores, not CWR predictions, expert editing
recommendations, or causal effects of feedback.

Run `python -B design.py AREL.csv GLAC.csv` to reproduce the roster.
The inputs must match the pinned bytes.
