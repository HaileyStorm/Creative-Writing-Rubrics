# Plot-guided story plausibility: prospective source test

The frozen seven-criterion confidence projection met this study's narrow practical transfer screen on 40 short stories. It improved pairwise agreement with the five-reader mean by **0.1490** over the canonical seven-criterion score and was **0.0181** above a direct plausibility judge. This is evidence about this source's plausibility judgments, not a promotion of the full CWR rubric or a finding that the projection is generally superior.

The [source study](https://aclanthology.org/2021.naacl-main.343/) reports 300 ROC stories and five crowd plausibility ratings per story. A fixed text-hash selection chose 40 before rating values were interpreted. The two Sol/high arms scored each story once, with tools disabled; all 80 saved first-attempt receipts were replayed before predictions were frozen. The source ratings and author-supplied RoBERTa scores were then matched to those exact texts. All 40 selected stories had five valid ratings from distinct worker IDs and a source-model score. The author score is an existing source-provided prediction, not a new model call.

Of 780 unordered story pairs, 62 human-mean ties are excluded, leaving **718 strict-reference pairs**. Correct order earns one point, a model tie earns half and an opposite order earns zero.

| Method | Pair credit | Correct | Model tie | Opposite | Spearman with reader mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Canonical seven-criterion score | 0.6581 | 301 | 343 | 74 | 0.5227 |
| Confidence projection of the same judgments | 0.8071 | 563 | 33 | 122 | 0.7755 |
| Direct 0–5 plausibility judge | 0.7890 | 439 | 255 | 24 | 0.8417 |
| Source-author RoBERTa prediction | 0.7437 | 534 | 0 | 184 | 0.6492 |
| Word count | 0.4533 | 318 | 15 | 385 | -0.1430 |

The projection gains discrimination by resolving ties, but it also gives **122 opposite strict orders** versus the direct judge's **24**. The direct judge has the higher Spearman correlation. Half-credit scoring and the direct judge's coarser 0–5 scale are important to that comparison; the table does not establish which system is better for every use.

The predeclared screen required at least 25 common cases and 100 strict pairs, projection minus canonical of at least +0.05, and projection no more than 0.03 below direct. All conditions were met. A 10,000-draw paired story bootstrap gives conditional 95% percentile intervals of **+0.0743 to +0.2306** for projection minus canonical and **−0.0436 to +0.0759** for projection minus direct. These intervals resample stories, not independent pairs or readers, and do not account for shared raters, source selection, or training and exposure overlap.

On their stated ranges, canonical scored 28/40 at its exact ceiling; direct scored 23/40 at its ceiling; the projection scored 0/40 exactly at its ceiling but 26/40 within the upper 10% of its 0–1 range. The reader mean was exactly 5 for 10/40 and within the upper 10% for 15/40. All four had zero exact or near-floor cases. The projection's confidence values are not established calibrated probabilities, and different ranges and scale granularity prevent interpreting their endpoint rates as interchangeable calibration measures.

## Scope and reproducibility

The five ratings per story are not five independent stories. The study source and source-model predictions differ from the earlier Next Chapter and CoheSentia studies, but shared ROC material, participants, other previous exposures and model pretraining are not ruled out. The source CSV contains inputs and answers together: the complete file was parsed in memory before the protocol, although no answer value or worker identifier was intentionally interpreted, retained or used in selection. Selection excludes exact normalized matches to the named prior panels only. The source's plausibility question is narrower than overall literary merit; the seven-leaf score is a partial coherence module rather than a full CWR assessment. Inherited native instructions, source-model training and the original reader presentation are not independently authenticated. The direct and CWR prompts and scales differ. These limitations, the mixed earlier source screens, and the direct judge's reversal count rule out general promotion based on this result alone.

[Frozen protocol](PROTOCOL.md) · [Aggregate](aggregate.json) · [Independent recount](independent-recount.json) · [Analysis](analyze.py) · [Recount source](recount.py). The published files contain no story text, individual predictions, worker IDs or reader scores. With the retained private study directory, `python recount.py --study-root PRIVATE_STUDY_DIR --output NEW_FILE.json` checks the source hashes, joins, all pair partitions and Spearman values against the aggregate. Recounting does not reproduce the bootstrap or authenticate provider execution. The analysis can also be rerun in a private copy containing the retained plan, prediction and reference files, with their recorded SHA-256 arguments; it creates a new aggregate exclusively. Local source execution and actual remote behavior are distinct evidence.
