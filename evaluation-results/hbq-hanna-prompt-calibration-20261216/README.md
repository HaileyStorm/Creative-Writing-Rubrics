# HANNA: prompt-held-out score calibration

On the previously opened balanced development panel, a dimension-specific offset lowered the direct baseline's mean absolute error, but a dimension-specific constant learned from the same training groups performed about as well. The constant makes no distinction between the two stories of a prompt. This challenges an interpretation of lower error alone as improved story evaluation.

The panel contains 48 stories, two from each of 24 prompt groups, with stored three-reader means for six dimensions. In each of 24 folds, we hold out both stories from one prompt. On the other 46 stories, we calculate, separately for each dimension, the median of reader mean minus baseline prediction. We add that offset to each held-out baseline score and clip to 0–5. We also calculate each dimension's median reader mean on those same training groups and use it as a constant prediction on the held-out pair. No model parameters or judge were trained, and no model call was made.

| Prediction on held-out prompts | Equal-group mean absolute error |
| --- | ---: |
| Original direct baseline | 1.2720 |
| Direct child20 | 0.8969 |
| Baseline plus fixed 1 | 0.7500 |
| Fixed 3 | 0.8241 |
| Baseline plus fitted dimension offset | 0.6372 |
| Fitted dimension-specific constant | 0.6296 |

Lower is better. Errors weight both stories, all six dimensions and all 24 prompt groups equally. The fitted offset's error minus the fitted constant's was +0.0075; it was lower in 11 groups and higher in 13. A 3,000-draw bootstrap of the 24 **already calculated** group differences gives [−0.0735, +0.0938]; it does not refit the folds or adjust for choosing this analysis after seeing the panel. It is a conditional sensitivity, not independent confirmation.

The six-dimension reader composite differed within all 24 prompts. The original baseline and fitted-offset baseline both agreed on 11 pairs, opposed eight and tied five; the fitted constant tied all 24. No offset-adjusted dimension value was clipped. Each fold applies the same dimension offsets to both stories, so their composite difference is unchanged. Absolute error and pair discrimination answer different questions; the offset does not improve this ordering.

This is a post-hoc development exercise, not a deployable calibration or a new human validation. The candidate and method were chosen after earlier results were visible. Folds share training stories and readers, and holdout by prompt does not prove independence from authors, pretraining or the reference process. The six-dimension direct baseline and child20 are **not** the canonical CWR leaf-bank score. A learned constant is an intentionally weak content-free control, not a competitor with diagnostic value. No held request was replayed, no new human reference was opened, and the result does not justify promotion.

The original and fixed-3 errors and all three original same-prompt ordering partitions reproduce the [balanced development report](../hbq-hanna-balanced24-development-v1/README.md); the prior fixed +1 result also matches. The [aggregate](aggregate.json) includes all method comparisons and source hashes. `analyze.py` verifies the original plan, terminal manifest and selected input/reference hashes, calculates exact rational fold errors, and emits aggregate counts. It requires the protected previously retained study and reference files, which are not redistributed. The same analyzer was rerun from the publication checkout; that replay is not an independent implementation or a new provider execution.
