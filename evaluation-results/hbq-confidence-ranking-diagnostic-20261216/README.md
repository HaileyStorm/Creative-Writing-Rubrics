# What the confidence projection changed in three comparisons

The confidence projection often improved ranking credit by ordering stories that the canonical score tied. In three saved comparisons, it rarely corrected a pair that the canonical score had already ordered incorrectly. This is a post-hoc diagnostic of those results, not an independent evaluation or evidence that confidence is calibrated.

Each panel compares a seven-criterion canonical score and a projection of the **same saved judgments**. The table excludes ties in the human reference. For pairs the canonical score ordered incorrectly, it reports what the projection did; for pairs the canonical score tied, it reports the projection's resulting direction. Pairs share stories and readers.

| Source and reference | Cases; strict pairs | Canonical wrong: still wrong / corrected / projection tie | Canonical ties: projection correct / wrong / tie | Previously correct pairs reversed by projection |
| --- | ---: | ---: | ---: | ---: |
| [Plot-guided plausibility](../hbq-plotguided-plausibility-20261215/README.md), five-reader mean | 40; 718 | 74 / 0 / 0 | 262 / 48 / 33 | 0 of 301 |
| [CoheSentia holistic coherence](../hbq-cohesentia-coherence-20261215/README.md), trained-rater consensus | 49; 815 | 69 / 4 / 0 | 85 / 8 / 0 | 3 of 649 |
| [Next Chapter coherence](../hbq-nextchapter-coherence-20261214/README.md), released crowd scalar | 47; 61 | 13 / 0 / 0 | 3 / 0 / 0 | 0 of 45 |

These add up to **156 retained errors out of 160 canonical errors**, four corrections and three newly reversed previously correct pairs. The sum is an accounting of the listed, dependent pair comparisons, not 160 independent experiments, a population error rate or a meta-analysis. Source overlap, shared readers and prior exposure are not ruled out. Plot-guided uses pooled pair credit; the Next Chapter primary result weights contexts equally, so the table's pooled counts do not reproduce its primary difference.

The original comparisons still matter: projection versus canonical/direct pair credit was 0.8071/0.6581/0.7890 on Plot-guided, 0.9018/0.8534/0.9141 on CoheSentia, and 0.7833/0.7611/0.7889 on the Next Chapter crowd panel. The first met its narrow prespecified screen; the other two did not. Their reported conditional intervals and source-specific caveats are in the linked reports. Direct and rubric prompts and score scales differ, and tie credit affects the comparison.

High-end concentration also persisted. On Plot-guided, 28/40 canonical scores reached the exact ceiling and 26/40 projected scores were within 10% of their upper endpoint. On CoheSentia the corresponding counts were 24/49 and 23/49. On the matched Next Chapter crowd cases, canonical had 11/47 exact ceilings and the projection had 11/47 within the upper 10%; direct had 13/47 near its ceiling. These distributions are not interchangeable calibration measures: the methods use different scales and score granularity.

The practical implication is to test mechanisms that can change an already strict but mistaken ordering, while also comparing them with direct judgments and simple controls. A confidence-based tie-break alone should not be presented as a repair of the underlying criteria. This diagnostic does not establish why a particular ranking was wrong, exclude useful discrimination gains, or justify changing the production rubric.

The [aggregate](summary.json) is reconstructed from three published aggregate files by [summarize.py](summarize.py): `python summarize.py --output NEW_FILE.json`. The script checks the three source hashes and reads no private stories, individual predictions or reader ratings. No new model or human judgments were collected for this synthesis.
