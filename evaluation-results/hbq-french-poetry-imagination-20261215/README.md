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

## Which criteria distinguished these poems?

A post-hoc inspection of the six saved criterion verdicts found that diction and avoidance of unrenewed clichés were both marked NO for all 19 poems. Compression was NO for 17 and YES for two. The concrete-image question was YES for 15, NO for three and not applicable for one; image relation was YES for 13, NO for five and not applicable for one. Figurative language was YES for eight, NO for seven and not applicable for four. Constant verdicts cannot distinguish these cases, but they are not by themselves evidence that the judgments are wrong.

For the two constantly negative questions, each of the 38 saved verdicts included at least one exact quoted substring from its poem. Literal matching establishes that those citations occur in the input; it does not establish that the quotation supports the verdict or that the judge understood the French. All poems came from one generator, and the data do not isolate language, generator, prompt or rubric effects.

On the 18 poems for which at least one of the two image questions was assessed, a post-hoc projection using only those two verdicts and their original relative weights earned **0.5616** pair credit across 146 strict reader-mean pairs. On exactly those same 18 poems, the original six-question score earned **0.4966**, and the direct imagination rating **0.7021**. The two-question projection tied 70 of those pairs. It omits other criteria and is not a full CWR score. Selection followed the results and the source question measures broader imagination, so this is a lead for independent testing, not proof that removing the other criteria improves the rubric.

For context, the same six question definitions were used in the earlier [English three-line imagery study](../hbq-poetry-imagery-matched-20261215/README.md). Across all 26 completed English poems, diction and compression were YES on all 26, and the no-cliché question was YES on 25 and NO on one. In the 19 French poems, diction and no-cliché were NO on all 19 and compression was NO on 17. The English denominator here includes the two poems in a reader-tied pair, so it differs from that report's 24-poem strict-reference comparison. These contrasting distributions show why the two batches compress at different ends; they do not establish that language caused the difference. Poem form, source and generator, supplied context and other conditions also differ. The [cross-cohort aggregate](criterion-cross-cohort-v1.json) and [reproducer](criterion_cross_cohort.py) use saved score hashes and do not use reader ratings.

The [criterion aggregate](criterion-diagnostic-v1.json) and [reproducer](criterion_diagnostic.py) use the frozen predictions, reader means, saved score and verdict files, and input bytes. They emit aggregate counts only. A separately implemented pair loop independently reproduced the two constant verdict counts and the image-only pair partition. No additional model or human judgment was made.

[Frozen protocol](PROTOCOL.md), [aggregate](aggregate.json), [independent recount](independent-recount.json), [analysis source](analyze.py), and [recount source](recount.py) omit individual poems, predictions and ratings. With the retained private study directory, run the recount with `python recount.py --study-root PRIVATE_DIR --output NEW_FILE.json`. The analysis requires the separately frozen private prediction and reference files with their SHA-256 arguments and creates its aggregate in a private copy. The recount checks the pair partitions and ranked correlations but does not authenticate provider execution or reproduce the bootstrap.
