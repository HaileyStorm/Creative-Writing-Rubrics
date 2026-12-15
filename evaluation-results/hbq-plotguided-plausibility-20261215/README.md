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

## What changed the ordering?

A post-hoc cross-tabulation clarifies the positive screen. Among the 718 pairs with different reader means, the canonical score already gave a strict order for 375: 301 agreed with the reader mean and 74 disagreed. The confidence projection preserved **every one** of those orders, including all 74 disagreements. Of the other 343 pairs, which canonical tied, projection ordered 262 in the reader-mean direction, 48 in the opposite direction and left 33 tied. Its entire 107-pair-credit advantage over canonical came from resolving ties; it did not correct a strict canonical error in this sample.

The direct judge tied 255 pairs. On those, projection agreed with the reader mean 150 times, disagreed 72 times and tied 33, gaining 39 credits relative to direct. Among 439 pairs direct ordered correctly, projection agreed on 412 and reversed 27; among the 24 direct ordered incorrectly, projection corrected one and retained 23. Those strict-order losses offset most of the tie-breaking gain, leaving projection ahead by 13 credits across all 718 pairs. The direct and projected scores have different scales and prompts, and half-credit for a tie affects the result.

This outcome-selected breakdown uses the same stories and reader means as the prospective test; it is not a second confirmation, an independent sample of pairs, or a causal explanation. It indicates improved score resolution on this panel, while providing no evidence that projection repairs the seven underlying verdicts. The [aggregate](pair-disagreement-v1.json) and [reproducer](pair_disagreement.py) use the retained private frozen predictions and references; no new model or reader judgment was collected. A separately written local recount matched both complete cross-tabulations.

## Comparison with individual ratings

The main analysis compares each method to the mean of all five source ratings. As a separate post-hoc reliability check, we compared pairs of individual 0–5 ratings. For each pair of stories, each of the five ratings on one story is paired with each of the five on the other: 19,500 rating-pair slots across 780 story pairs. The two ratings were originally collected separately; their ordering is not a direct pairwise human vote. We exclude 6,511 tied rating pairs, leaving 12,989 strict slots. These slots reuse the same 40 stories and workers and are not independent observations.

For a descriptive reader reference, remove the selected rating from each story and compare the mean of its other four ratings. The same selected rating pair determines the reference direction for that comparison and for each fixed model prediction. This excludes each selected **rating** from its own story's mean; a worker may nevertheless have rated the other story and appear in its four-rating mean.

| Method | Agreement credit on strict rating slots | Correct / tied / opposite slots |
| --- | ---: | ---: |
| Other four ratings per story | 0.8424 | 10,571 / 743 / 1,675 |
| Confidence projection | 0.8160 | 10,443 / 312 / 2,234 |
| Direct plausibility judge | 0.8079 | 8,792 / 3,404 / 793 |
| Source-author RoBERTa | 0.7447 | 9,673 / 0 / 3,316 |
| Canonical seven-criterion score | 0.6881 | 6,289 / 5,298 / 1,402 |
| Word count | 0.4641 | 5,882 / 292 / 6,815 |

Among the 1,820 strict slots where the *same* worker rated both stories, that worker's two ratings were excluded from both four-rating means. Credits were 0.8514 for the other-four mean, 0.8181 for the projection and 0.8157 for direct; 978 additional same-worker slots were tied. This subset also reuses workers and stories. Neither calculation is a human ceiling or a representative estimate of reader reliability.

A 2,000-draw paired story bootstrap, holding the selected workers and their ratings fixed, gives projection-minus-direct a descriptive 95% percentile interval of **−0.0393 to +0.0509**. The aggregate also reports intervals against the other-four mean. It does not resample workers, correct possible cross-story worker overlap, or address source selection and pretraining. This analysis uses the already-opened ratings and fixed predictions; no new human assessment or model call was made. The [aggregate](reader-reliability-v1.json) and [reproducer](reader_reliability.py) contain no individual ratings or worker identifiers. With the retained private study directory, run `python reader_reliability.py --study-root PRIVATE_STUDY_DIR --output NEW_FILE.json`.

## Scope and reproducibility

The five ratings per story are not five independent stories. The study source and source-model predictions differ from the earlier Next Chapter and CoheSentia studies, but shared ROC material, participants, other previous exposures and model pretraining are not ruled out. The source CSV contains inputs and answers together: the complete file was parsed in memory before the protocol, although no answer value or worker identifier was intentionally interpreted, retained or used in selection. Selection excludes exact normalized matches to the named prior panels only. The source's plausibility question is narrower than overall literary merit; the seven-leaf score is a partial coherence module rather than a full CWR assessment. Inherited native instructions, source-model training and the original reader presentation are not independently authenticated. The direct and CWR prompts and scales differ. These limitations, the mixed earlier source screens, and the direct judge's reversal count rule out general promotion based on this result alone.

[Frozen protocol](PROTOCOL.md) · [Aggregate](aggregate.json) · [Independent recount](independent-recount.json) · [Analysis](analyze.py) · [Recount source](recount.py). The published files contain no story text, individual predictions, worker IDs or reader scores. With the retained private study directory, `python recount.py --study-root PRIVATE_STUDY_DIR --output NEW_FILE.json` checks the source hashes, joins, all pair partitions and Spearman values against the aggregate. Recounting does not reproduce the bootstrap or authenticate provider execution. The analysis can also be rerun in a private copy containing the retained plan, prediction and reference files, with their recorded SHA-256 arguments; it creates a new aggregate exclusively. Local source execution and actual remote behavior are distinct evidence.
