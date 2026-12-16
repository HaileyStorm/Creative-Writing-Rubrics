# HANNA: matched external evaluator comparison

An independently posted, reportedly fine-tuned Qwen evaluator has saved outputs for **15 of the 48 stories** in our previously opened [balanced HANNA development panel](../hbq-hanna-balanced24-development-v1/README.md). On those same 15 stories, its reported six-dimension scores had lower mean absolute error than our two saved direct judges and two simple controls. All 14 matched prompts also occur in the external project's stated fine-tuning inputs. This is a small, post-hoc comparison with prompt-level training overlap, not independent validation or a comparison against the full canonical CWR score.

We matched both exact story and exact prompt bytes, with one external output per matched story. The matched stories cover 14 of the original 24 prompt groups; just one group contributes both of its two stories. All 15 external records have six numeric scores in the stated 1–5 range. We compare them with the same previously opened, three-annotation human means and the two existing direct Sol/high six-dimension outputs. Each dimension is weighted equally; within each prompt group available stories are weighted equally, then the 14 groups equally. Lower mean absolute error is better.

| Method | Equal-group, equal-dimension MAE |
| --- | ---: |
| Original direct baseline, 0–5 | 1.0694 |
| Baseline plus one, clipped to 1–5 | 0.6766 |
| Child20 direct judge, 0–5 | 0.7401 |
| Externally reported fine-tuned Qwen, 1–5 | 0.6071 |
| Constant 3 | 0.9286 |

The baseline-plus-one rule was previously selected after other development results; it is not a prospective calibration. Constant 3 ties every pair. The external Qwen result is lower in aggregate error, but this small selection does not establish general superiority. A fixed-seed 2,000-draw resampling of the 14 observed prompt groups gives conditional 95% percentile ranges for Qwen minus baseline-plus-one of [−0.2063, +0.1012], for Qwen minus child20 of [−0.3115, +0.0476], and for Qwen minus constant 3 of [−0.5794, −0.0675]. These are post-hoc sensitivities conditional on these groups and shared references, not population guarantees. The same stories, six dimensions and raters recur and are not independent observations.

For a separate descriptive ranking, average the six dimensions per story and compare all 105 story pairs; one human-mean tie leaves 104 strict pairs. Pair credits are baseline 0.6442 (63 agree, 8 ties, 33 opposite), baseline-plus-one 0.6442, child20 0.6731 (67, 6, 31), Qwen 0.6442 (64, 6, 34), and constant 3 0.5000 (104 ties). This averages distinct constructs, and almost all pairs cross prompts. Only one prompt group has two matched stories: baseline agreed with that reference, child20 reversed it, and Qwen and constant 3 tied. One pair cannot support a meaningful within-prompt ranking.

| Human dimension | Baseline | Baseline +1 | Child20 | External Qwen | Constant 3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Relevance | 0.9048 | 0.5952 | 0.8452 | 0.6071 | 0.7024 |
| Coherence | 1.7500 | 0.9167 | 0.8571 | 0.6190 | 0.5238 |
| Empathy | 0.9762 | 0.5952 | 0.6190 | 0.7024 | 1.1071 |
| Surprise | 0.6429 | 0.7619 | 0.6548 | 0.4048 | 1.2857 |
| Engagement | 1.1905 | 0.5238 | 0.8512 | 0.7857 | 0.8810 |
| Complexity | 0.9524 | 0.6667 | 0.6131 | 0.5238 | 1.0714 |

Across 90 story–dimension slots, the original baseline returned the exact floor 0 on 3/90 and was within the lowest 10% on 14/90; child20 returned 0/90 at the floor and 4/90 near it. On the external evaluator's stated 1–5 range, both exact and near-floor rates were 12/90. The shifted baseline's floor and near-floor rates were each 3/90; constant 3 had neither. All methods had 0/90 exact and near-ceiling scores. These counts pool distinct dimensions and are not interchangeable calibration measures.

The [external repository](https://github.com/cromonHarry/hanna-story-evaluator/tree/a0f64d8eddc971e8207d82f0658dce29f06a8913) identifies the saved outputs as a fine-tuned Qwen evaluator. Its 212 output prompt/story pairs exactly match its declared 212-row test file in order. All 15 selected story texts are absent by exact match from its 844-row stated original training split and its 5,061-row stated final fine-tuning file, but **all 15 prompts**, across 14 distinct groups, are present in both. This checks file contents, not what was actually used to train or run the hosted model; paraphrased story, model-pretraining and other exposure remain possible. The output file's 90 reported human means agree with our stored means to within 0.00005; 36 match to within 1e-9. We use the original stored means for every method.

The source script says failed Qwen parsing can result in zeros; such values are unavailable, not valid 1–5 scores. No matched record had an out-of-range score. The saved file and source are third-party reports: their actual execution, model identity, fine-tuning, provider and reader presentation were not independently authenticated. Prompts, scoring scales, global instructions and evaluation settings differ. The original panel was amended after failure and its references previously opened. No new model or human judgment was collected here, and no unsupported claim of independent confirmation or full-rubric improvement follows.

[Aggregate](aggregate.json) · [split-overlap counts](split-overlap-v1.json) · [matched analysis](analyze_matched.py) · [split check](split_overlap.py). The public files contain no stories, individual predictions or reader scores. With the retained private input and prior-study files in their original layout, the scripts accept `--study-dir PRIVATE_STUDY_DIR`; the analyzer also requires `--freeze-file PRIVATE_REFERENCE` and a fresh `--output` path. They read the full external files but decode numeric results only for the 15 matched, previously analyzed stories. The original 48 human means are selectively projected from the same already-opened private reference; the rest of that private reference is not decoded. During exploratory format checks, the first external training row and first external result row were also decoded in memory; only field names and string lengths were displayed, not their rating values, and their identities were not recorded. These checks do not contact a provider or retrain a judge.
