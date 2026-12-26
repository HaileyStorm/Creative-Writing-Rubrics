# Can a vivid image be inert? A transfer screen, not poetry confirmation

The [source study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12675506/)
includes non-poetic three-line controls adapted from generated texts.
The study deliberately minimized figurative language and emotional depth.
This offers a test of a potential mismatch in the [graded imagery scale](../hbq-graded-imagery-41-20261223/criterion.txt):
a clear sensory impression may receive only 2/4 if it does not carry
meaning. A reader can still picture it clearly. The controls use the same
study and participant pool. Neither their provenance nor their text form
supports independent literary confirmation.

## Input audit

Run `python -B inventory.py PATH_TO_RETAINED_225B_PAYLOAD_ROOT` with the
pinned local source preparation. No ratings or new grades enter this audit.
Of 70 controls, exclude C004 (source variant) and C001 (Table 1 example).
The latter has a different last word in the retained stimulus and the
published table, so normalized exact text matching alone would miss it.
Across all 210 source items there were no duplicate normalized texts.

The 68 remaining texts have 2,278 possible pairs. **709 have equal word
counts**, including 90 also in the same presentation block. Another 208
share only a block. There are 3, 25, 27, 11, 1 and 1 texts of lengths
5 through 10 respectively. Pairs reuse texts. Counts precede any reader
ties, missing ratings or model failures. Membership SHA-256 (sorted IDs,
LF separated, no trailing LF):
`3c9895b674542bc1f7bf51835b0d1f8db9260f51f0714bcf51523c1dd739a0fd`.

The old preparation has ten planned rows for 63 items and thirty for
five. These are not receipts. Prior grading and reader exposure must be
reconciled before use. No claim of unused material, no dispatch and no
permission to retry a previous request follow from this inventory.

## Can these texts be matched to reader trials?

**All 68 have full-text identities, but not every block agrees.** C025
and C026 share the same first line, type and assignment block. A lookup
using just those fields cannot distinguish them. The retained identity
projection instead matched all 3,570 control rows by full text without
first-line fallback: 3,519 via the PDF whitespace rule and 51 via the
spreadsheet alias for excluded C004. Do not assign ambiguous first lines
by trial position.

Add `--trials PATH_TO_RECONCILIATION_226_RESULT_001 PATH_TO_ACQUISITION_01`
to the inventory command. All 51 participant file digests agree across
the two manifests. Require one valid unique marker at the start of each
30-trial group for that group to count, then check the assigned block.
For the 68 selected texts, 3,358 of 3,468 slots pass. Exclude 30 with
malformed markers, 20 with repeated markers and 60 other mismatches.
There are 47–51 consistent slots per text. These are **not valid rating
counts**. The audit uses identity records, not the values or proof of
what was actually displayed. No missing trial may be filled by inference.

**593 of 709 equal-length pairs have different reader membership** even
before missing values. The two texts share 44–51 compatible reader files;
44 files qualify on all 68 texts. Comparing two separate panel means could
mistake a change in readers for a change in imagery. For the primary
ordering, use only readers with valid imagery on both texts in each pair.
Count zero-overlap pairs as missing and zero mean differences as ties.
Recompute the shared set within each resample. Report separate item means
as a sensitivity and for scale error. Pairwise means need not produce a
transitive ranking; do not turn them into a single reader score per text.

The [versioned OpenNeuro metadata](https://raw.githubusercontent.com/OpenNeuroDatasets/ds006648/1.0.0/dataset_description.json)
declares CC0. The retained control PDF matches the release annex digest
`97e8b92bb3335b8377767d121dd5910567ccf79780d6b3d1d24fbc2a3c28dbb2`.
The source declaration is distinct from provider approval. Only aggregate
findings and code are included here.

## Does reader matching matter on the previously opened poems?

**The small first-pass lead over direct vividness changes sign.** On the
[earlier 41 poems](../hbq-graded-imagery-41-20261223/README.md), 40 had
reader means. Restricting each comparison to readers who rated both poems
reversed 23 of 780 pair directions, turned nine strict orders into ties
and broke one tie. That leaves 771 strict pairs rather than 779.

| Method | Separate panels, first → repeat | Shared readers, first → repeat | Shared net stable | Equal length, shared first → repeat |
|---|---:|---:|---:|---:|
| Graded imagery | .6444 → .6399 | .6414 → .6453 | .2646 | .5814 → .5756 |
| Direct vividness | .6438 → .6611 | .6472 → .6634 | .3048 | .5349 → .5640 |
| Six questions | .5205 → .5340 | .5227 → .5344 | .0687 | .4884 → .5058 |
| Confidence | .6207 → .6001 | .6252 → .6051 | .2270 | .5756 → .5407 |
| Word count | .6393 | .6420 | no repeat | .5000 |

Credit gives half for a model tie. Net stable is (right twice minus
wrong twice) / strict reader pairs. Graded minus direct was −.006
[−.101, .083] then −.018 [−.108, .073]; net stable difference −.040
[−.213, .122]. Against six questions, graded gained .119 [.019, .201]
then .111 [−.007, .201]. On 86 equal-length pairs, three reader orders
reversed. Graded led direct by .047 [−.106, .169] then .012 [−.180, .183].
The comparisons do not establish superiority over direct judgment.

Run `python -B shared.py PATH_TO_OPENED_41_POEM_STUDY`. This sensitivity
uses the original two readings and 4,000 joint reader and poem bootstrap
draws (seed 20261224, percentile 95% intervals). Each draw uses the same
reader weights on both poems and drops ties or missing overlap. All draws
had strict pairs. An independent reader-ID intersection recount matched
the point totals. No control ratings were used or original outcomes replaced.

## Baselines before reader access

Run `python -B baselines.py PATH_TO_RETAINED_225B_PAYLOAD_ROOT LANCASTER_CSV`.
Use whitespace word count and the [earlier perceptual lookup](../hbq-poetry-perceptual-strength-20261223/PROTOCOL.md)
on these controls only. Of 462 tokens, 349 matched; all 68 texts have
at least one match. Average Minkowski3.perceptual over matched occurrences.
The two methods agree on 923 pairs and disagree on 646. The lookup
separates all 709 remaining pairs tied on length. No correctness or
repeat-grading claim follows. The prediction commitment is
`94eaed432e4339c84185af10e954b01625bf7eb64fc8650b689ec84e7b0cd75c`.

## Prospective development question

The [seven-word screen](PROTOCOL.md) fixes the first comparison to the
largest length group: 27 texts and 351 possible pairs. The remaining 41
controls stay outside this test. The [renderer](design.py) produces plan
SHA-256 `6099308db611ef0336400c70d66de0c2e457aadd942dc73ae606971e8222092e`.
This is a design commitment, not evidence of collection or eligibility.

[Analysis](analyze.py) takes verified projections in matching text order:
27 rows by 51 reader columns (zero means missing), assignment blocks,
two dictionaries of rating vectors and the exact sensory lookup values.
Differences are resolution minus comparator. The function score is only
a diagnostic. The analysis does not authenticate receipts or open source
files. Its inputs must first pass the protocol's collection and join checks.

Compare two separate judgments of **perceptual resolution** and **literary
function** with the existing combined scale and direct vividness. Resolution
asks how specifically a reader can locate or sense an event without adding
unstated details. Function asks what the writing loses if that detail is
removed. Keep both outputs visible, but use resolution alone to predict
reader imagery. Do not award resolution for thematic importance or require
metaphor. A successful split should distinguish equally short literal texts
that the combined scale ties, without merely trading ties for reversals.

Before any collection, freeze exact prompts, scoring, repeats and source
eligibility. Freeze verified predictions before projecting reader imagery.
Use within-control equal-word pairs as primary, all control pairs and
same-block equal-word pairs as sensitivities. Do not pool poems with
controls: a method identifying text type could appear accurate without
ranking either group well. Report matched first and repeat agreement,
persistent errors, ties, reversals, floor/ceiling, coverage, mapped error
and paired reader/text resampling. Word count earns half credit by
construction on strict equal-length pairs. A lookup replay is not a second
reading. A favorable result could motivate literary testing; it would not
validate the function judgment or change a default.
