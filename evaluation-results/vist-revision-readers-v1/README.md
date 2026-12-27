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

## Can one other reader change the recommendation?

**Yes.** Among 162 edits favored on sharing, deleting just one peer
could reverse 47 recommendations and reduce another 15 to a tie.
For craft the corresponding counts were 61 and 19 of 201. These
are worst cases over deletions, not frequencies on a second grading.

After excluding the focal reader, remove each remaining ID in turn
from both versions wherever present. Compare means, since one side
may now have three ratings and the other four. The stricter rule takes
an edit only if both the pooled decision and every deletion favor it.
Otherwise keep the draft. The focal outcome below is the change in
willingness to share (edit minus draft), on the original 1–5 scale.

| Select using | Selected | ≤−2 | −1 | 0 | +1 | ≥+2 | Points per 100 opportunities [95% range] |
|---|---:|---:|---:|---:|---:|---:|---:|
| Always edit | 349 | 10 | 57 | 192 | 74 | 16 | 8.31 [−1.49, 18.73] |
| Craft | 201 | 5 | 36 | 104 | 46 | 10 | 5.44 [−2.92, 13.96] |
| Craft survives every deletion | 121 | 3 | 26 | 55 | 31 | 6 | 2.58 [−3.77, 9.02] |
| Sharing | 162 | 4 | 21 | 86 | 43 | 8 | 8.60 [1.55, 15.66] |
| Sharing survives every deletion | 100 | 1 | 17 | 49 | 27 | 6 | 6.30 [.79, 11.80] |

The stricter sharing rule avoided three drops of at least two points
but gave up two gains that large. Across all changes it lost 2.29
points per 100 [−2.67, 7.32] versus pooled sharing. Pooled sharing
itself beat always editing by only .29 [−6.53, 6.61]. That difference
was negative for AREL and positive for GLAC. No rule advances.

These exploratory point totals assume equal spacing; the counts let
readers inspect severity without that assumption. Retained drafts add
zero across the 349 opportunities. Ranges use the same 4,000 paired
photo-group resamples as above. Run `python -B severity.py AREL.csv GLAC.csv`
for [the full −4 to +4 counts](severity.json). A separate subtraction
of each deleted rating from panel totals reproduced the pooled and
retained histograms and the reversal/tie counts. Development only.

## Should two panels have to agree before keeping an edit?

**No advantage demonstrated.** Requiring two two-reader panels to
prefer the edit on craft avoided 19 losses but gave up 26 improvements
relative to pooling all four readers. The difference was −2.00 net
improvements per 100 opportunities [−5.79, +1.53]. It was +2.03 for
AREL and −3.71 for GLAC. The [frozen screen](PANELS.md) failed.

| Choose edit when… | Selected | Better / equal / worse for the excluded reader | Missed gains | Net per 100 [95%] |
|---|---:|---:|---:|---:|
| Both panels prefer its craft | 97.8 | 30.0 / 45.8 / 22.0 | 60.0 | +2.30 [−1.50, 6.23] |
| Four readers prefer its craft on average | 201 | 56 / 104 / 41 | 34 | +4.30 [−1.92, 10.61] |
| Both panels prefer sharing it | 66.3 | 22.2 / 31.5 / 12.6 | 67.8 | +2.73 [−.62, 6.13] |
| Four readers prefer sharing it on average | 162 | 51 / 86 / 25 | 39 | +7.45 [2.29, 12.63] |
| Always | 349 | 90 / 192 / 67 | 0 | +6.59 [−.27, 13.71] |
| Never | 0 | 0 / 0 / 0 | 90 | 0 [0, 0] |

Keep the original otherwise. Net counts better minus worse across
all 349 opportunities, including ties. Requiring craft agreement
also trailed sharing agreement by .43 per 100 [−3.69, +2.98 for
craft minus sharing] and always editing by 4.29 [−9.58, +.72].
The best point estimate, pooled sharing, beat always editing by
only .86 [−3.93, +5.25] in an exploratory comparison.

### How often did the panels agree?

| Signal | Same strict choice / opposite / one tie / two ties | Right / wrong together | Net stable [95%] | Mean score drift | Floor / ceiling |
|---|---:|---:|---:|---:|---:|
| Craft | 144.5 / 117.9 / 79.6 / 7.0 | 37.2 / 34.1 | .020 [−.083, .115] | 15.0% | 0 / 1.0% |
| Sharing | 103.4 / 98.6 / 130.8 / 16.2 | 25.9 / 25.2 | .005 [−.072, .086] | 21.4% | .3% / 11.7% |

For each focal reader and case, exclude that reader from both versions,
then enumerate all balanced splits of the remaining ratings, keeping
shared IDs on one side. Each slot has 6, 10, 18 or 36 ordered splits;
average within slot first. Fractional counts are expectations, not extra
readers. Drift is the absolute difference between panel averages as a
percentage of scale range, across both versions. Endpoint rates count
panel means. Only the 157 strict focal choices contribute to joint
correctness and net stable (right minus wrong together divided by 157).
Mean individual panel credit was .510 for craft and .518 for sharing.

These are different readers within a split, not repeated judgments by
one person. The 4,000 photo-group resamples condition on the recorded
readers. A second enumeration assigned IDs directly to unlabeled panels
and reproduced both methods' decisions and agreement counts. Run
[panels.py](panels.py) with the two original CSVs for [all results](panels.json).
No additional cases or edit conditions were opened.

## Should we adjust for generous and strict readers?

**Keep ties visible.** The [calibration test](CALIBRATION.md) estimated
how far each reader usually scored above or below peers on the same
version of other stories. Subtracting those offsets eliminated 27 sharing
ties on strict focal choices. It also selected 14 more edits the focal
reader rated worse and one fewer they rated better. Craft failed the
primary screen. These findings concern this adjustment, not calibration
in general.

| Pick edit when higher | Better / equal / worse selected | Better missed | Strict credit | Net per 100 [95% range] |
|---|---:|---:|---:|---:|
| Craft | 56 / 104 / 41 | 34 | .529 | 4.30 [−1.92, 10.61] |
| Adjusted craft | 56 / 112 / 43 | 34 | .513 | 3.72 [−2.77, 10.35] |
| Sharing | 51 / 86 / 25 | 39 | .570 | 7.45 [2.29, 12.63] |
| Adjusted sharing | 50 / 95 / 39 | 40 | .497 | 3.15 [−2.99, 9.55] |
| Always edit | 90 / 192 / 67 | 0 | .573 | 6.59 [−.27, 13.71] |
| Always keep | 0 / 0 / 0 | 90 | .427 | 0 [0, 0] |

Net counts better minus worse selected per 100 of 349 opportunities.
Strict credit gives half for ties on 157 unequal focal ratings. Adjusted
craft minus raw was −.57 [−3.21, 1.81] net per 100 (+1.92 AREL, −1.63
GLAC), and −2.87 [−7.12, 1.14] against always editing. Adjusted sharing
minus raw was −4.30 [−7.87, −.61]. In a follow-up count, breaking raw
sharing ties in favor of editing added two gains, ten unchanged ratings
and eleven losses. This accounts for nine of the fifteen net gains lost.

| Disjoint two-reader panels | Same strict / opposite | One / two ties | Net stable [95% range] |
|---|---:|---:|---:|
| Craft | 144.5 / 117.9 | 79.6 / 7.0 | .020 [−.083, .115] |
| Adjusted craft | 172.3 / 149.0 | 27.7 / 0 | −.010 [−.127, .101] |
| Sharing | 103.4 / 98.6 | 130.8 / 16.2 | .005 [−.072, .086] |
| Adjusted sharing | 128.4 / 179.6 | 41.1 / 0 | −.005 [−.092, .082] |

Both agreement and disagreement rose as ties disappeared. These are
expected counts over the balanced splits above, using shared historical
data for calibration, not repeat grading. The focal reader and the entire
current photo group were excluded from offset estimation. Of 1,564
nonshared rating slots across comparisons, 29 lacked other observations
and used zero adjustment. Shared readers' offsets cancel. Adjusted
differences have no fixed rating endpoints. The paired photo-group
ranges condition on estimated offsets and the observed readers.

Run [calibration.py](calibration.py) with the same two CSVs, in AREL,
GLAC order. It checks raw counts against the earlier panel analysis.
A separate calculation applied fractional offsets to each individual
score and enumerated reader subsets, matching all adjusted choices
and split counts. [Full results](calibration.json). No reserved cases
or other edit conditions entered the analysis.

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
