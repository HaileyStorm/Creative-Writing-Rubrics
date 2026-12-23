# Do sensory words predict a poem's imagery rating?

A simple word lookup outperformed both the six-question CWR image score and direct vividness on the ten Porter–Machery poems in all three reader groups. **It did not win consistently on other poems.** On Chaudhuri it trailed direct vividness by .171 and length by .139. On the first on006648 panel it fell below chance.

This [frozen development screen](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/b326924c01be99b82fc5cd632cd2458dae7759a3/evaluation-results/hbq-poetry-perceptual-strength-20261223) passed for the two additional groups. Keep this as a low-cost comparator for future imagery tests. It is not a replacement for the rubric. Word ratings cannot tell us whether an image develops, carries meaning or changes a poem's effect.

## Same ten poems, different readers

The earlier [Porter–Machery comparison](../hbq-porter-machery-poetry-imagery-20261216/README.md) used 230 readers given no authorship information. We froze the new scores, code and decision rule before interpreting imagery responses for two further groups: readers told that all poems were AI-generated, or that all were human-written. These labels describe the instructions to readers, not the poems' actual origins. Each group saw the same ten poems. The predictors received no framing information.

| Readers told | Readers | Strict / tied reader-mean pairs | Perceptual | Visual only | CWR | Direct | Words |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nothing (previously opened) | 230 | 45 / 0 | .6000 | .5111 | .2556 | .3667 | .4667 |
| AI-generated | 237 | 44 / 1 | .5909 | .5000 | .1932 | .3750 | .5227 |
| Human-written | 229 | 45 / 0 | .5556 | .4667 | .1889 | .3667 | .5556 |

Every reader had one valid imagery rating per poem. The lookup agreed with the reader mean on 26 of 44 strict pairs in the AI frame and 25 of 45 in the human frame, without predictor ties. The screen required all ten poems and at least 30 strict pairs in each additional group, a gain of at least .05 over CWR, and no loss against direct vividness or length. A tie against length qualified; it was not a win.

| Perceptual minus comparator | AI frame, 95% interval | Human frame, 95% interval |
|---|---:|---:|
| CWR | +.3977 [.0256, .7262] | +.3667 [.0122, .6970] |
| Direct vividness | +.2159 [−.2619, .6216] | +.1889 [−.2683, .6447] |
| Word count | +.0682 [−.5250, .5641] | .0000 [−.5611, .5641] |

These paired intervals jointly resample poems and readers within each group. The large gains over CWR partly reflect its unusually low scores here. Comparisons against direct vividness and length are imprecise. New reader keys on old poems are not independent item confirmation. Previous inspection exposed study aggregates, survey metadata and the no-information results; the original CSV was decoded during identity inspection. We do not estimate a causal framing effect.

## Other exposed panels

| Panel | Poems | Strict / tied reader-mean pairs | Perceptual | Visual only | CWR | Direct | Words |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chaudhuri | 25 | 299 / 1 | .5719 | .6722 | .4548 | .7425 | .7107 |
| on006648 sensory | 27 | 351 / 0 | .4843 | .5043 | .5342 | .6097 | .5399 |
| on006648 expansion | 28 | 377 / 1 | .5809 | .5676 | .5119 | .5650 | .5411 |

The paired perceptual-minus-direct intervals were [−.3351, −.0124], [−.2902, .0467] and [−.1360, .1577] respectively, conditioning on the saved reader means. The two on006648 panels share a reader pool. The reference questions differ across datasets. No predictions or outcomes from the remaining on006648 reserve were used.

## Method and reproduction

The [Lancaster Sensorimotor Norms](https://doi.org/10.3758/s13428-019-01316-z) by Lynott, Connell, Brysbaert, Brand and Carney provide ratings for 39,707 English concepts. We averaged the published perceptual strength field over matched word occurrences in each poem, including repetitions. Visual strength alone is a secondary measure. The [protocol](PROTOCOL.md) fixes tokenization, matching, comparator definitions and missingness. Of 2,880 tokens, 2,613 matched. Coverage ranged from 60% to 100% by poem. All 90 poem records remained eligible. Unmatched words, word senses, negation and syntax can all matter to imagery.

Higher scores predict higher mean ratings. Agreement earns 1, a predictor tie ½ and reversal 0 on strict reader-mean pairs. All paired percentile intervals use 4,000 draws per panel, seed 20261223, with zero undefined draws. They do not account for model reruns or multiple comparisons. [Aggregate](aggregate.json) includes all partitions and contrast intervals. [Prediction commitments](freeze.json) include the vocabulary gaps by panel. A separate local recount using the original ten input files reproduced the perceptual, CWR, direct and word-count partitions in all three groups.

With Python, NumPy, the [published norms CSV](https://osf.io/48wsc/) and retained private study inputs, run the [analyzer](analyze.py) from this directory. Use fresh output paths:

```text
python -B analyze.py --studies STUDIES --live LIVE --norms NORMS.csv --freeze --output new-freeze.json
python -B analyze.py --studies STUDIES --live LIVE --norms NORMS.csv --output new-aggregate.json
```

The first command computes scores without reading the response CSV or separate reference files. The second requires an exact match to the committed freeze before projecting ratings. Frozen source files and authorizations are unchanged. No new provider judgments, individual ratings, poems or private paths are distributed.
