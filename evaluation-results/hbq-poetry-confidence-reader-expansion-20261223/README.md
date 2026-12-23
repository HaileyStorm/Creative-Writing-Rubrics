# Poetry imagery: do confidence rankings agree with individual readers?

On 28 additional poems, the confidence projection eliminated every model tie but scored only **0.011 above direct vividness** against individual readers. The paired 95% interval spans −0.061 to +0.084. This is too uncertain to prefer confidence as an ordering rule. Neither the confidence projection nor the tie-break is a change to canonical scoring.

Both on006648 panels are exposed development data. Each of 51 behavioral readers contributes equally: first average within that reader's strict poem pairs, then average across readers. A correct ordering earns 1, a model tie 0.5 and a reversed ordering 0. A reader tie or a missing rating removes the slot for every method. The peer comparator uses the average of the 43–50 *other* readers who rated both poems. It has far more observations than one model judgment and is not a human ceiling.

| Equal-reader ordering credit | 27 poems | 28 poems |
|---|---:|---:|
| Canonical six-leaf image score | .5231 | .5036 |
| Confidence projection | .6004 | .5656 |
| Direct vividness | .5610 | .5545 |
| Direct vividness, confidence breaking ties only | .5859 | .5637 |
| Whitespace word count | .5026 | .5436 |
| Other readers | .6443 | .6652 |

The projection averages the saved confidence for YES and one minus confidence for NO using the assessed leaf weights, excluding unassessable and inapplicable leaves. It uses self-reported confidence, not a calibrated probability. The tie-break preserves every strict direct ordering.

| Reader–pair slots | 27 poems | 28 poems |
|---|---:|---:|
| Possible | 17,901 | 19,278 |
| Missing at least one rating | 1,014 | 1,058 |
| Reader ties | 5,118 | 5,197 |
| Strict | 11,769 | 13,023 |
| Model ties: canonical / confidence / direct | 10,818 / 62 / 3,422 | 12,073 / 0 / 3,493 |
| Readers favoring confidence / equal / favoring direct by credit | 30 / 2 / 19 | 29 / 0 / 22 |

| Paired difference with 95% percentile interval | 27 poems | 28 poems |
|---|---:|---:|
| Confidence − canonical | +.0773 [.0156, .1402] | +.0620 [−.0036, .1315] |
| Confidence − direct | +.0394 [−.0212, .1001] | +.0111 [−.0608, .0835] |
| Tie-break − direct | +.0248 [.0010, .0480] | +.0092 [−.0186, .0385] |
| Confidence − other readers | −.0439 [−.0997, .0201] | −.0996 [−.1728, −.0170] |

The change in confidence's advantage over direct between panels is −.0283 [−.1221, .0613]. The smaller point estimate on the second panel does not establish a real difference between panels. The second panel's gap to the peer comparator does suggest that eliminating ties alone leaves substantial disagreement with readers.

The 4,000 bootstrap draws (seed 20261223) resample reader identities together across panels and poems separately within panels. Pair weights are products of sampled poem multiplicities. Each draw recomputes peer directions after removing every copy of the focal reader, requiring at least two distinct remaining peers. No draw was undefined. Earlier fixed-peer intervals need not match. The original 27-poem pooled counts for canonical, confidence, direct and peers reproduce exactly. The [aggregate](individual-v2.json) includes pooled counts, intervals and source hashes.

These comparisons condition on retained predictions. They do not capture model rerun variability, source selection, possible differences in presentation, or the fixed block design. The panels share readers. No new ratings or model calls were used. Agreement with imagery ratings does not demonstrate literary effectiveness or revision utility.

## Reproduction

The [calibration correction](../hbq-poetry-confidence-scoring-step-20261221/README.md)
changed the source file used to load the two panels. This analysis calls
its panel loader, not its calibration calculation. Repeating the analysis
with the corrected source reproduced every estimate, count and interval
in `individual-v2.json`. Only `script_sha256` and `source_sha256` differ.
The complete rerun output has SHA-256
`13021583e71e74528b5651d7391d360bfea0752d308b9805e0d044cb298ea4f9`.

From the repository root on the original host, with Python and NumPy, point STUDIES to the retained private studies directory, LIVE to the original live acquisition root, ADAPTERS to the private graded-imagery adapter directory and SCRIPT to [individual.py](individual.py). Choose an unused output path. The script verifies historical inputs and both private adapter hashes, reconstructs reader means, and writes only aggregate results.

```powershell
python -B $SCRIPT --studies $STUDIES --live $LIVE --adapters $ADAPTERS --output $OUTPUT
```

The public aggregate alone is insufficient for regeneration. Private poems, participant records, native receipts and per-case predictions are excluded.
