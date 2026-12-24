# Can other readers identify a revision someone would rather share?

**The craft proxy failed.** Other readers' focus, coherence and detail
ratings predicted 52.9% credit versus 57.0% for their sharing ratings and
57.3% for always picking the edit. On 349 matched reader–case comparisons
the reader rated the edit higher 90 times, the original higher 67 times,
and both equally **192 times**. The following results concern only the
157 strict comparisons (46 AREL, 111 GLAC).

| Other-reader signal | Right / tied / wrong | Pooled credit | AREL | GLAC |
|---|---:|---:|---:|---:|
| Focus + coherence + detail | 79 / 8 / 70 | .529 | .500 | .541 |
| Willingness to share | 76 / 27 / 54 | .570 | .576 | .568 |
| Always edit | 90 / 0 / 67 | .573 | .543 | .586 |
| Always tie | 0 / 157 / 0 | .500 | .500 | .500 |
| Focus | 71 / 17 / 69 | .506 | .522 | .500 |
| Coherence | 63 / 23 / 71 | .475 | .435 | .491 |
| Detail | 77 / 16 / 64 | .541 | .543 | .541 |
| Visual grounding | 65 / 22 / 70 | .484 | .500 | .477 |
| Sounds human | 82 / 24 / 51 | .599 | .652 | .577 |

Craft minus sharing: −.041 [−.126, .040]; craft minus always edit:
−.045 [−.142, .042]. Leaving one focal reader ID out at a time gave
gaps of −.074 to −.020 and −.088 to −.015 respectively. Only 16
distinct recorded IDs and 52 photo groups contributed strict judgments;
ID equivalence across files is not independently verified. “Sounds human”
is a secondary comparison, not a selected replacement or a measure of
actual authorship. The 150 reserved cases stay closed.

**Why exclude the focal reader?** In a post-hoc check, including their
own scores in the five-person means raised sharing credit to .713 and
craft to .564. These are contaminated estimates: for sharing, the
predictor now contains the target itself. Conversely, on the 147 strict
comparisons with another common reader, limiting both panels to those
other common readers reduced sharing from .554 to .493 and craft from
.510 to .446. That changes panel size as well as membership.

Five development cases had no common reader. Each side still has 745
ratings per scale. For sharing, 42 original and 27 edited ratings hit
the floor; 250 and 272 hit the ceiling. On 1–5 integer scales these
also cover the outer 10%. The [aggregate](result.json) includes all
rating distributions and intervals. Run `python -B analyze.py AREL.csv GLAC.csv`
to regenerate it. A separate photo grouping and panel subtraction check
reproduced the pooled directions. No CWR feedback was used for these edits.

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
