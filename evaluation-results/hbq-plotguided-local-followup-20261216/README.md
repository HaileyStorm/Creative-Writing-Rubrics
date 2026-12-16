# Plot-guided plausibility: local-sequence follow-up

The local-sequence tie-break did **not** meet its preselected improvement screen. On 40 additional stories, it achieved **0.8702** pairwise agreement credit with reader-mean plausibility, compared with **0.8657** for the direct judge. Its gain of **0.0045** was below the required **0.03**. It exceeded the direct-then-length control, but both conditions were required. This is a same-source development follow-up, not independent confirmation or a reason to promote a scoring change.

All **40 planned stories** had both judgments and five valid reader ratings. Of 780 unordered story pairs, 106 tied in reader mean and were excluded, leaving **674 strict-reference pairs**. Correct ordering earns one point, a model tie one half, and the opposite ordering zero.

| Method | Agree | Model tie | Oppose | Pair credit |
| --- | ---: | ---: | ---: | ---: |
| Direct 0–5 plausibility | 501 | 165 | 8 | 0.8657 |
| Direct, then local-sequence confidence on ties | 561 | 51 | 62 | 0.8702 |
| Direct, then seven-leaf confidence projection on ties | 592 | 11 | 71 | 0.8865 |
| Direct, then longer text on ties | 567 | 7 | 100 | 0.8464 |
| Canonical seven-leaf score | 488 | 132 | 54 | 0.8220 |
| More words | 203 | 14 | 457 | 0.3116 |
| Source-author model | 555 | 0 | 119 | 0.8234 |

The author-model comparison has values for the same 40 cases and 674 pairs; its predictions are source-supplied, not a new model call. The full-projection tie-break is a comparator, not the preselected candidate. It performed better than the local tie-break here, while producing more opposite orders than direct scoring; this observed result does not establish a prospectively validated winner.

Among the 165 direct ties, local-sequence values resolved 114 and were equal on 51; none were unavailable. The rule preserves every strict direct ordering, which the analysis checked. The 114 resolved pairs produced only three net credits over direct's half-credit ties. A 2,000-draw paired story bootstrap gave a descriptive 95% interval of **−0.0375 to +0.0529** for local tie-break minus direct, and **−0.0441 to +0.0917** versus direct-then-longer. It resamples these selected stories, not readers or independent pairs; the intervals do not resolve source or prior-exposure uncertainty.

Canonical scores were at the floor for 3 of 40 stories and at the ceiling for 21; direct scores were at the floor for none and at the ceiling for 20. These are different scales and are not interchangeable calibration measures. The projected seven-leaf scores had no exact endpoints, with 3 near the lower and 21 near the upper outer 10% of their 0–1 range.

## Design and limits

The [source study](https://aclanthology.org/2021.naacl-main.343/) uses five reader plausibility ratings per story. The next 40 eligible stories followed the original fixed selection order after the first 40; the tie-break, controls, 30-story/200-pair minimum and +0.03 screen were specified before these selected ratings were interpreted. The candidate was chosen after observing the [earlier 40-story study](../hbq-plotguided-plausibility-20261215/README.md). The full source file had been parsed in memory earlier, so the remaining ratings cannot be called never decoded. Shared stories and raters, possible prior-task and model-training exposure, uncertain source rights and reader presentation, and the distinction between plausibility and literary quality limit the conclusion. Seven criteria are a partial coherence instrument, not the full CWR rubric. Confidence is not established as a calibrated probability.

Current-account Sol/high was requested with tools disabled and one attempt per arm. The original process joined after 40 cases and 80 arms; all 80 retained receipts were replayed and predictions frozen before the selected references were joined. Local receipt replay does not authenticate backend execution or prove physical contact cardinality. No previously held request was resent.

[Protocol](PROTOCOL.md) · [Aggregate](aggregate.json) · [Analysis](analyze.py). The public files contain no individual stories, predictions, ratings or worker IDs. With the retained private predictions/references and score directories, run:

```text
python analyze.py --study-root PRIVATE_STUDY --scores-root PRIVATE_SCORES --output NEW_FILE.json --prediction-sha256 ff1455c30d7f2a27b7e445b34a7f7e984f24877238309fa8fcdafa21e80480fe --reference-sha256 31c2c8ae72b9c10b01fb3cec86789ecd6d8b8926b07bc3a6d0d684d67049c4c4
```

The script checks the frozen prediction, reference and per-score hashes and reproduces the aggregate, including the seeded bootstrap. A separately written recount reproduced every method's pair partition. The aggregate SHA-256 is `7b2f5314f74f3081951c3f1cb51c3e81cda91b2968c54a09f532837f8c98e6f9`. Reproduction does not itself establish provider identity or human presentation.
