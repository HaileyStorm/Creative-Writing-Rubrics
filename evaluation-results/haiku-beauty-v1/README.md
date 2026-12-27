# Japanese haiku: can novice ratings predict expert beauty rankings?

**The novice mean passed the frozen development screen.** On 20
haiku, the two panels agreed on 72 of 90 orders. Novices tied two
and reversed 16. With half credit for ties this gives .811, ahead of
ink count by .367 [.210, .456] and constant tie by .311 [.167, .371].
These are two human panels, not a model result. The 20 reserve items
remain closed.

| Predictor | High ambiguity right / tied / wrong | Low ambiguity right / tied / wrong | Equal-block credit [95% range] |
|---|---:|---:|---:|
| Novice beauty mean | 39 / 2 / 4 | 33 / 0 / 12 | .811 [.667, .871] |
| Ink count | 23 / 0 / 22 | 17 / 0 / 28 | .444 [.351, .506] |
| Ink height | 20 / 0 / 25 | 16 / 3 / 26 | .417 [.371, .501] |
| Ink width | 24 / 10 / 11 | 20 / 10 / 15 | .600 [.524, .653] |
| Always tie | 0 / 45 / 0 | 0 / 45 / 0 | .500 [.500, .500] |

Expert means had no ties or unavailable pairs. Novice credit fell
from .889 on high ambiguity to .733 on low. All 4,000 reader resamples
were defined. Ranges condition on these poems; they do not establish
transfer to new authors or estimate variation over poems.

## How stable were the human rankings?

| Panel and ambiguity | Same strict / reversed / one tie / two ties | Mean absolute drift (1–7) | Individual floor / ceiling of 200 |
|---|---:|---:|---:|
| Expert, high | 37 / 7 / 1 / 0 | .33 | 2 / 3 |
| Expert, low | 33 / 3 / 9 / 0 | .21 | 6 / 3 |
| Novice, high | 37 / 5 / 3 / 0 | .40 | 10 / 2 |
| Novice, low | 31 / 11 / 3 / 0 | .37 | 6 / 5 |

The two halves contain ten different readers each. No full-panel
item mean hit 1 or 7. Against individual experts, the other 19 experts'
means earned .746 on high ambiguity (446 right, 12 ties, 148 wrong;
294 focal ties excluded) and .666 on low (397, 23, 193; 287 excluded).
Individual agreement and panel-mean agreement have different targets;
neither measures repeated grading by the same judge.

All 20 novice rows qualified. Of 27 expert rows, six missed the
progress cutoff and one was excluded by the authors' rule. The 40
retained IDs were distinct and all 800 development beauty ratings
present. An independent pair loop reproduced all ten method partitions.
Separate row loading and within-reader differences reproduced the
half-panel comparisons, drift and expert exclusions from peer means.

Run `python -B benchmark.py inventory.json haiku_expert.R novice_cw20.csv expert_cw20.csv`
with NumPy and the [inventory below](#reproduce-the-metadata-check).
The [aggregate](benchmark.json) includes counts by rating and item
mean bins (nearest integer, half up), plus paired differences.
[Original design](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/7b74eba30fded23071aac8773b710b92fbe43fa2/evaluation-results/haiku-beauty-v1).

## Stimulus audit

The [expert–novice study](https://doi.org/10.1016/j.poetic.2024.101944)
links to [OSF 8gxsu](https://osf.io/8gxsu/). Both exports point to the
same 40 graphic URLs for all six questions. All 40 returned distinct
PNG files and distinct nonblank grayscale rasters, each 302 × 756.
This establishes a present-day graphic join, not historical delivery
or exact transcription. The first question measures beauty, not
[imagery vividness](../hbq-graded-imagery-41-20261223/SOURCES.md#haiku-the-third-question-differs-across-studies).
The paper's group findings were known before this design.

## Frozen item split and simple controls

Use the authors' high ambiguity items 1–20 and low items 21–40.
Within each, sort by SHA-256 of ASCII `beauty-v1:` plus the lowercase
grayscale digest. Take ten for development and ten for reserve.
The [roster](layout.json) covers all 40 once. This is an item split,
not a split by reader, author or underlying poem. Keep the reserve
closed pending checks for related texts, overlap and prior exposure.

Composite onto white, convert to grayscale and count pixels below
128. Predict higher beauty for more ink, greater height or greater
width of the ink bounding box, separately. These deliberately simple
controls measure typography as well as writing. No fitted direction,
OCR or use of filenames as predictors. Include a constant tie.

| Development block | Pairs | Height ties | Ink ties | Width ties | Height and ink strictly oppose |
|---|---:|---:|---:|---:|---:|
| High ambiguity | 45 | 0 | 0 | 10 | 21 |
| Low ambiguity | 45 | 3 | 0 | 10 | 18 |

The two size measures are not interchangeable. No reserve rankings were computed.

## Human benchmark before model comparison

The [analysis script](https://osf.io/8gxsu/) (`haiku_expert.R`, SHA-256
`cc5a3d497c152c07efb258d4d9d6e5710c2667ee92022ee5a994ff17bb4c9c12`,
lines 39–57, 79, 99–111) drops two metadata records after the header,
requires progress strictly above 90, excludes one specified expert ID,
and maps seven ordered responses to 1–7. Use its exact mapping and
exclusion. Keep the raw first rating (beauty), not liking or a centered
score. Check missingness, eligibility and repeat IDs before aggregation.
Stop on unexpected coding or duplicate respondent IDs. Do not publish
identifiers, text, graphics, per-item outcomes or raw responses.

Primary question: within each ambiguity block, does the novice mean
rank the same items as the expert mean better than ink count and
constant tie? Use only development columns, require complete ratings
on those 20 items per retained reader and report exclusions. Count
strict expert pairs, reference ties and unavailable pairs separately.
Give half credit for predicted ties, weight blocks equally, and report
the two other controls on the same support. Report score distributions
and exact endpoints at both reader and mean levels. Use 4,000 independent
whole-reader resamples per panel (seed 80159), paired across methods,
recomputing means and ties; report undefined draws. This conditions
on the chosen poems. Report individual expert agreement with other
experts excluding self. Split each panel into disjoint halves by
alternating eligible rows in file order and report strict agreements,
reversals, one/two ties and absolute mean drift. This is inter-reader
stability, not repeat grading or a human ceiling.

Only consider further study of the novice proxy if both primary gaps
are positive in each block and both pooled lower 95% percentiles exceed
zero. No automatic reserve opening. The study's expert group is not a
panel of professional editors. No CWR or model results are implied.
Before any model evaluation separately freeze the exact accessible
input, allowed use, prompts, repeat design and comparison rules.

## Reproduce the metadata check

With Python 3.10+ and Pillow (tested with 12.3.0), use the two pinned
exports in OSF's raw data folder. Only the two survey header records
are parsed. [design.py](design.py) fetches the public graphic URLs
and outputs a private inventory; save stdout as UTF-8. Then run
[layout.py](layout.py) to verify its digest and generate the aggregate.

```
python -B design.py novice_cw20.csv expert_cw20.csv > inventory.json
python -B layout.py inventory.json
```

A changed or unavailable graphic requires a new source assessment.
