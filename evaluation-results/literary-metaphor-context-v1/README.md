# Does context make a literary metaphor more meaningful?

**Do not advance the four-check diagnostic.** Only one check varied:
whether the text supplied specific support. A coherent reading, a specific
relation and a substantive inference were each marked present in all 88
linked judgments. The result mostly distinguished whether context was
*shown*, not which metaphors benefited most from it. Direct judgment
also failed to rank gains reliably. Keep the other 43 expressions reserved.

## Does the Figurative Archive supply independent ratings?

**No new matched context panel in this file.** The [Figurative
Archive](https://doi.org/10.5281/zenodo.17829093) literary CSV has 532
entries. Of these, 413 carry the IUSS NEPLab MetaLiterary flag (116
poetry entries, 293 prose, four unclassified). All 4,130 corresponding
norm cells are empty across the five measures with and without context.
This finding concerns the pinned Data.zip, not every file or future
version. Entries are metaphors, not necessarily distinct works.

The other 119 entries are marked Bambini et al. (2014). Comparing
nonempty meaningfulness fields against the [original
workbook](https://doi.org/10.1371/journal.pone.0105634.s001) by
case-folded letter tokens gives:

| Condition | Workbook | Archive | Shared targets | Shared development targets |
|---|---:|---:|---:|---:|
| Alone | 115 | 115 | 115 | 22 |
| In context | 65 | 65 | 64 | 22 |

Equal row counts conceal a mismatch. The workbook has a value in
AH22 for the target matching FA_LIT019, whose archive field is blank.
FA_LIT020 has a populated field but its counterpart AH23 is empty.
The discrepancy affects one of the 43 reserved workbook targets.
Keep the original workbook binding; do not fill gaps by row position,
infer which source is correct, or treat the archive as replication.
The 22 development items retain coverage. No rating equality is implied.

Run `python -B archive_coverage.py Data.zip FILE.xlsx` here. The script
checks both file hashes and parses the source tables, testing only
field presence for ratings. It does not compare, convert or output
reserved scores. No new model judgments or changes to the split.

## Repeated judgments of meaning

The [follow-up protocol](PROTOCOL.md) was frozen before grading, after
the lexical development analysis. All 176 fresh Sol/high sessions
(22 items × two conditions × two methods × two passes) passed receipt
replay. A separate calculation from the original messages and workbook
matched the point estimates and rank counts. This repeats one model
and order, not independent judges or different presentation orders.

| Target | Method | Credit, first → repeat | Right / wrong twice | Stable / reversed / tied twice / tied once | Mean drift | Ceiling, first → repeat |
|---|---|---:|---:|---:|---:|---:|
| Alone | Direct | .564 → .564 | 78 / 49 | 131 / 0 / 100 / 0 | .000 | 11 → 11 |
| Alone | Four checks | .500 → .509 | 0 / 0 | 0 / 0 / 210 / 21 | .045 | 0 → 1 |
| In context | Direct | .511 → .500 | 0 / 0 | 0 / 0 / 210 / 21 | .045 | 21 → 22 |
| In context | Four checks | .476 → .502 | 5 / 15 | 20 / 0 / 190 / 21 | .045 | 21 → 20 |
| Change | Direct | .493 → .463 | 54 / 64 | 120 / 0 / 91 / 20 | .045 | 0 → 0 |
| Change | Four checks | .467 → .533 | 3 / 16 | 19 / 0 / 172 / 40 | .091 | 0 → 0 |

All 22 items were scored in each cell. No floors. With integer scores
on 1–5 and differences on −4 to +4, 10%-near endpoints equal exact
endpoints. Credit includes half for a tie on 225, 228 and 227 strict
reader pairs respectively. Stable means strict on both passes in the same
direction. The four stability counts include reader ties.

On change, four checks minus direct earned −.026 [−.223, .088] then
+.070 [−.075, .155]. Net stable credit (right twice minus wrong twice
over 227) was −.057 versus −.044, a gap of −.013 [−.447, .190].
Mean absolute change error was .624 versus .811, gap −.187 [−.370, .145].
The diagnostic failed the first-pass and net stability requirements.
Intervals use 4,000 paired author resamples; six authors cannot establish
generalization. See [all estimates and answer transitions](comparison.json).

Two exploratory checks explain why lower error is insufficient:

- Predicting **+1 for every item** gave .612 absolute error. The
  diagnostic minus constant gap was +.012 [−.125, .081]. The constant
  cannot rank any pair. This comparison was added after seeing the
  frequent 4-to-5 transition.
- Among the 168 strict reader pairs tied by the diagnostic twice,
  167 had identical binary answers within each pass in both conditions.
  The other pair had identical per-check changes. No fixed additive
  reweighting can split those change ties. On the 167, direct was right
  twice on 30, wrong twice on 58, and tied at least once on 79.

## Did reading the passage help predict gains?

**No repeatable advantage here.** For each method and pass, keep the
isolated judgment and pretend the contextual rating is always five.
This predicts a gain of five minus the isolated score without reading
the passage. Compare that with the actual two-judgment gain. The
direct judge departed from five on just one item on the first pass
and none on the second. The checklist departed on one, then two.

| Method / pass | Credit assuming five | Actual credit | Change [95% range] | Pairs improved / worse / unchanged |
|---|---:|---:|---:|---:|
| Direct 1 | .463 | .493 | +.031 [.000, .115] | 17 / 3 / 207 |
| Direct 2 | .463 | .463 | .000 [.000, .000] | 0 / 0 / 227 |
| Four checks 1 | .500 | .467 | −.033 [−.039, .000] | 3 / 18 / 206 |
| Four checks 2 | .537 | .533 | −.004 [−.039, .113] | 19 / 21 / 187 |

Across 227 strict reader pairs, the contextual checklist judgment
improved credit twice on **3 pairs and worsened it twice on 17**.
These are changes relative to the control, including moves into or
out of a tie. They differ from counting correct or incorrect strict
orders twice. Direct improved no pair twice. Mean absolute gain error
changed by −.014 [−.041, .000] for direct and +.035 [−.048, .091]
for the checklist. Neither method justifies an extra contextual
judgment for this prediction on these data.

This exploratory control was chosen after observing saturation. It
reuses each isolated reading, so its repeatability comes entirely from
that reading. The same 4,000 paired author resamples keep both passes
together; a zero interval on pass two reflects identical predictions.
The result concerns the judges' use of context, not whether context
helps human readers. Keep the 43 reserved expressions closed.
Run [headroom.py](headroom.py) with the workbook and private projection
as below, omitting the digest argument (pinned in code). A separate
pair enumeration verified the [aggregate](headroom.json) changes.

## Reproducing the comparison

The [analysis](compare.py) requires a complete verified projection.

Run `python -B compare.py FILE.xlsx PROJECTION.json PROJECTION_SHA256`.
The private projection binds the plan and terminal hashes and supplies
one row per scheduled prompt in order: slot, prompt SHA-256 and result
without the rationale. A digest alone does not authenticate execution.
The analysis joins expressions by text across the two source tables.
Absolute errors and drift use rating points. Rank reversals and ties
cover all 231 pairs; right and wrong require a strict reader difference.
For the repeat index, the stable rate uses all pairs; the correct-both
rate uses only strict reader pairs. Both omit pairs of duplicate copies
of the same item in the author resamples.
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
