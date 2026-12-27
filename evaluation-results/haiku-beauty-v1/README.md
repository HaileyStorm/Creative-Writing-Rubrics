# Japanese haiku: can novice ratings predict expert beauty rankings?

**Stimulus and design audit, no outcomes.** The [expert–novice study](https://doi.org/10.1016/j.poetic.2024.101944)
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

Thus the two size measures are not interchangeable. Neither has been
compared with any human outcome. No reserve rankings were computed.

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
