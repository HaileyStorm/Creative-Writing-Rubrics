# French poetry: reader imagination diagnostic

On 19 short French generated poems, a direct imagination rating agreed with the reader-mean order more often than the six-criterion CWR image/language score. This small comparison tests a narrow reader question, not overall poetry quality or a full CWR assessment.

The [source paper](https://computationalcreativity.net/iccc22/wp-content/uploads/2022/06/ICCC-2022_10S_Ha%CC%88ma%CC%88la%CC%88inen-et-al..pdf) reports 20 French-speaking crowdworker ratings for each of 20 four-line model-generated poems. Its fourth question asks whether a poem evokes imagination. We use the q_4 CSV column as the corresponding mean, based on the paper's listed order; the exact survey-to-column mapping is not independently verified. Imagination is broader than sensory imagery.

All 20 poems were selected without intentionally interpreting their individual ratings. The full CSV rows had previously been parsed in memory as strings, and the paper's examples and aggregate results were seen; pretraining and other exposure are unknown. The first CWR attempt failed during local client startup and remains held. The remaining 19 source poems were frozen before references were interpreted, and the paired CWR and direct requests completed. All 38 saved first-attempt receipts were replayed before the prediction freeze. The exclusion leaves 19/20 cases, not a complete panel.

Nine of 171 poem pairs tie on the reader mean, leaving 162 strict-reference pairs. Correct order earns one point, a model tie half a point and an opposite order zero.

| Method | Pair credit | Correct / tied / opposite | Spearman |
|---|---:|---:|---:|
| Six-leaf CWR canonical score | 0.4815 | 63 / 30 / 69 | -0.0246 |
| Confidence projection of those verdicts | 0.4691 | 76 / 0 / 86 | -0.0784 |
| Direct 1–5 imagination rating | 0.6759 | 85 / 49 / 28 | 0.5193 |
| Word count | 0.6049 | 95 / 6 / 61 | 0.2700 |

The frozen exploratory criterion required at least 15 matched cases, 60 strict pairs and direct-minus-canonical credit of at least 0.05. The observed difference was +0.1944, with a conditional 2,000-draw story-bootstrap percentile interval of +0.0372 to +0.3600. This screen is not a release or promotion criterion. Pairs share poems and possibly readers; the bootstrap resamples poems but not readers and does not account for source selection, missingness or exposure.

The canonical score used seven distinct values, with two exact and near floors and no near ceilings on its 0–100 scale. The projection used 19 distinct values, one near floor and no near ceiling on 0–1; direct used three values, with no values within the outer 10% of its 1–5 scale. More distinct scores did not improve agreement here. These ranges and questions differ; neither the lack of a ceiling nor these counts identifies why this source differs from the earlier English-poetry results.

The poems come from one generation system; the judge, context and prompts differ from the original reader setting. One held case, the inferred column mapping and potential rater, corpus and model-training overlap limit interpretation. These are reader ratings, not expert judgments or a human ceiling. No claim is made that either method measures general literary merit.

[Frozen protocol](PROTOCOL.md), [aggregate](aggregate.json), [independent recount](independent-recount.json), [analysis source](analyze.py), and [recount source](recount.py) omit individual poems, predictions and ratings. With the retained private study directory, run the recount with `python recount.py --study-root PRIVATE_DIR --output NEW_FILE.json`. The analysis requires the separately frozen private prediction and reference files with their SHA-256 arguments and creates its aggregate in a private copy. The recount checks the pair partitions and ranked correlations but does not authenticate provider execution or reproduce the bootstrap.
