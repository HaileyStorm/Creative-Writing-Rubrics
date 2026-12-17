# Literary excerpt reading ease: a source-distinct screen

The previously promising CWR comprehensibility confidence projection **did not pass** its fixed practical screen on 30 literary excerpts from the CLEAR corpus. Its pair-ordering credit was 0.461, versus 0.476 for canonical CWR, 0.479 for a direct model judgment, 0.625 for Flesch Reading Ease, and 0.547 for inverse word count. The projected score was 0.0149 below canonical, 0.0184 below direct, and 0.1644 below Flesch. The screen required at least +0.05 against canonical and no worse than -0.03 against each of direct and Flesch.

The target is the source's Bradley–Terry estimate of how easily students would understand each excerpt, derived from teachers' paired judgments. It is **not** an actual student comprehension test, a general measure of literary quality, or 435 independent human comparisons. The source is public and may have appeared in model training; it is distinct from the earlier IDEST source but model and reader independence are not established.

## Matched results

All 30 planned excerpts had both model predictions and the necessary source values. There were 435 strict teacher-estimate pairs and no exact teacher-estimate ties. Each row uses the same 30 excerpts and pairs. Model ties receive half credit.

| Method | Agree | Tie | Oppose | Pair credit | Spearman rho |
| --- | ---: | ---: | ---: | ---: | ---: |
| CWR seven-leaf canonical score | 18 | 378 | 39 | 0.476 | -0.160 |
| CWR confidence projection | 185 | 31 | 219 | 0.461 | -0.118 |
| Direct comprehensibility, 1–9 | 79 | 259 | 97 | 0.479 | -0.078 |
| Flesch Reading Ease | 272 | 0 | 163 | 0.625 | 0.388 |
| Inverse whitespace word count | 234 | 8 | 193 | 0.547 | 0.128 |

Canonical CWR and the confidence projection were within the upper 10% of their scales for 28/30 excerpts; direct scores were in the upper 10% for 22/30. More distinctions from the confidence projection did not improve its ordering against these teacher estimates. Confidence is not shown to be a calibrated probability. Flesch is a simple readability formula and does not measure general writing quality.

A fixed-seed 2,000-draw paired passage bootstrap gives confidence-projection-minus-canonical 95% interval [-0.126, +0.092], minus-direct [-0.114, +0.076], and minus-Flesch [-0.323, -0.011]. These intervals condition on the selected excerpts, saved predictions and fitted teacher estimates; they do not resample teachers, address shared raters, establish source independence or adjust for all prior studies. Each pair shares excerpts with many others. The direct model question asks generic comprehensibility, whereas the teachers judged ease for students in grades 3–12; the target and instructions differ. One author appeared per selected excerpt in the released metadata, which does not prove independent source populations.

## Design and provenance

Before interpreting any teacher estimate or published readability formula, 30 rows were selected by fixed salted source-ID hash from 295 source rows marked literary and CC BY 4.0. No score, formula, length, title, author or model output informed selection. Literary includes poetry and drama, so the source was not restricted to prose fiction. The CWR bundle's declaration was changed to literary excerpt while retaining the original seven comprehension criteria; the earlier IDEST evaluation used a prose-story contract. This change, and the difference between literary comprehensibility and educational reading ease, limit direct cross-study inference.

The existing CWR confidence projection and direct 1–9 prompt were fixed before the reference values were opened. Thirty CWR and 30 direct current-account Sol/high requests ran serially with tools disabled and one logical attempt each. The original local process joined with exit code 0; all 60 native receipts were replayed and predictions frozen before selective reference projection. Receipt replay is not proof of one physical transmission per request. Previously held requests and reservations were not released or replayed.

The [CLEAR corpus](https://github.com/scrosseye/CLEAR-Corpus) and its [paper](https://doi.org/10.3758/s13428-022-01802-x) provide the source. The exact workbook is bound by SHA-256 `e87a19a29c12a441e0c4f11a4e49897ff24ac7dff240ee7397283a050a902cc7`. The authors' repository states CC BY-NC-SA 4.0 for the dataset; individual excerpt licenses are separately reported. This package redistributes aggregate results only, not individual source passages, predictions or teacher estimates.

[aggregate.json](aggregate.json) contains all aggregate counts, score ranges, missingness, bootstrap and a descriptive uncertainty-separation sensitivity. [analyze.py](analyze.py) reproduces it from the separately retained prediction freeze, selective reference projection and selection file. It requires `--study-dir`, `--selection-file`, a new `--output`, `--freeze-sha256 cba09b624f579e64cbc2d47a2278bcebbaccab36246425a703955332a08aa286`, and `--reference-sha256 fb4c02224844efc9df1acfbff79555a5f60911512b826043d9b2333e3c974df6`. It checks source commitments, uses no provider and emits no individual scores or text. The public aggregate has SHA-256 `ce8ff41a68656736a661768c6c1331e4e89cd9e54971249581df66395a0ac796`; the actual local original-join and 60-receipt replay are retained separately. An independently written pair recount reproduced all five pair partitions; it did not independently verify the bootstrap.

This negative prospective screen does not justify promoting the confidence projection or changing canonical CWR. It evaluates one narrow reading-ease construct on a small, source-selected panel; it does not prove the rubric cannot help other tasks or writers.
