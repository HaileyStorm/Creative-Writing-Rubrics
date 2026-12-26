# Can a vivid image be inert? A transfer screen, not poetry confirmation

**The split score missed the [frozen screen](PROTOCOL.md).** On 27
seven-word texts, rating perceptual resolution separately from literary
function improved ordering credit over the combined scale by 2.6 then
2.4 percentage points. Both gains fell short of five points. Direct
vividness ranked better on both passes. Leave the six-word follow-up
closed. Resolution had the lowest mapped error on both readings; that
does not rescue the primary ranking test.

| Method | Credit first → repeat | Right / wrong twice | Tied twice / once | Flips | Net stable [95% interval] |
|---|---:|---:|---:|---:|---:|
| Resolution | .730 → .728 | 190 / 34 | 107 / 17 | 0 | .448 [.203, .593] |
| Combined graded | .704 → .704 | 160 / 18 | 170 / 0 | 0 | .408 [.163, .530] |
| Direct vividness | .754 → .743 | 198 / 28 | 86 / 36 | 0 | .489 [.214, .667] |
| Function (diagnostic) | .639 → .562 | 70 / 9 | 195 / 72 | 2 | .175 [.000, .317] |
| Lancaster lookup | .664 | — | — | — | — |
| Word count | .500 | — | — | — | — |

Each pair uses only readers who rated both texts. All 1,340 eligible
ratings were valid (47–51 per text); 37 slots failed the block checks.
All 351 pairs had overlap. Three reader ties leave 348 strict pairs.
Credit gives half for a model tie. Net stable is (right twice − wrong
twice) / 348. The two fixed baselines have no second judgment.

| Resolution minus comparator | First [95% interval] | Repeat [95% interval] | Net stable difference [95% interval] |
|---|---:|---:|---:|
| Combined | +.026 [−.062, .114] | +.024 [−.059, .110] | +.040 [−.128, .220] |
| Direct | −.024 [−.111, .059] | −.014 [−.109, .091] | −.040 [−.215, .143] |
| Lancaster | +.066 [−.068, .174] | +.065 [−.072, .177] | — |

Intervals resample texts and readers jointly, with 4,000 paired draws;
none lacked support. On 42 strict same-block pairs, resolution scored
.655 → .631 against direct .726 → .762. Using separate reader means
gave 350 strict pairs, resolution .729 → .726 and direct .744 → .733.

**What changed?** Of 170 combined ties, resolution was right on 64
then 59, wrong on 24 then 25. It made 59 consistently correct and 23
consistently wrong distinctions, with no reversals. But it retained
only 131 of the 160 consistently correct combined rankings. Of the 18
consistently wrong rankings, none became consistently correct. This
improvement came from separating ties, not repairing persistent errors.

| Method | Floor first → repeat | Changed / 27 | Mean absolute drift (raw) | Mapped MAE first → repeat |
|---|---:|---:|---:|---:|
| Resolution 0–4 | 6 → 7 | 1 | .037 | .207 → .216 |
| Combined 0–4 | 9 → 9 | 0 | .000 | .296 → .296 |
| Direct 1–7 | 4 → 3 | 3 | .111 | .243 → .231 |
| Function 0–4 | 21 → 22 | 3 | .111 | — |

No score reached its ceiling. Error compares item means and model
scores after mapping each scale's endpoints to 0 and 1. Function and
resolution share a response. Vividness ratings do not validate function.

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

## Reproduction and scope

The [seven-word screen](PROTOCOL.md) fixes the first comparison to the
largest length group: 27 texts and 351 possible pairs. The remaining 41
controls stay outside this test. The [renderer](design.py) produces plan
SHA-256 `6099308db611ef0336400c70d66de0c2e457aadd942dc73ae606971e8222092e`.
The [design commit](https://github.com/HaileyStorm/Creative-Writing-Rubrics/commit/2726dc6fd24003d324ec87a296521a01d4e3864c)
preceded grading. A metadata search found no matching identifiers or
hashes in the checked records, but skipped sensitive and large files
and could not certify unusedness. Two complete passes used 162 distinct
recorded GPT-6.1 Sol high sessions, tools off, 81 prompts repeated once,
no retries. Local replay checked all receipts before opening selected
imagery values. See [reservation chain](../linked-completed-census-v1/README.md).

From this directory in the source tree with NumPy installed, run
`python -B compare.py PAYLOAD_ROOT LANCASTER_CSV FROZEN_PREDICTIONS READER_PROJECTION`
to regenerate [the aggregate](results.json) from retained private inputs.
[The comparison](compare.py) binds the plan and predictions and checks
all four repeated outputs against the shared-reader diagnostic. A
separate full-text join and pair enumeration matched all three panels,
score changes, endpoint counts and mapped errors.

| Private projection | SHA-256 |
|---|---|
| Verified scores | `4aced721846d716ac72511040d6e49850a8c991cc587836a0d44d3ce8e58e62d` |
| Selected valid reader ratings | `80d7c98bffa52990f9f6f13104cbb6a80c70004c950f90d6449cce3262f0b2ba` |

[Analysis](analyze.py) takes verified projections in matching text order:
27 rows by 51 reader columns (zero means missing), assignment blocks,
two dictionaries of rating vectors and the exact sensory lookup values.
Differences are resolution minus comparator. The function score is only
a diagnostic. The analysis does not authenticate receipts or open source
files. Its inputs must first pass the protocol's collection and join checks.

The split response measures **perceptual resolution** and **literary
function** separately. Resolution
asks how specifically a reader can locate or sense an event without adding
unstated details. Function asks what the writing loses if that detail is
removed. Only resolution predicts reader imagery. The analysis keeps
poems and controls separate: distinguishing text type would not show
that a method could rank either group well.
