# Saved semantic distance on the TTCW development cohorts

This retrospective comparison adds a published, precomputed text feature to the same already-opened TTCW expert-criterion and HBQ-RS data used in the [adjacent-coherence comparison](../hbq-ttcw-saved-coherence-v1/). All 29 prior source texts matched exactly one public text by SHA-256; public text and saved metric IDs and indices agreed. The 28-story all-five and 29-story HBQ-numeric cohorts overlap and remain below the original 33-work shared-coverage target.

The fixed feature is `originality_analysis.semantic_distance`, with higher distance treated as higher for this descriptive comparison. The authors' [published implementation](https://github.com/grmarco/the-reader-is-the-metric/blob/0dffad637c18724f562f09760d8acd928f247a9d/0_2_compute_text_metrics/metrics/originality.py) averages one minus embedding cosine similarity to the reference texts; the shown [caller](https://github.com/grmarco/the-reader-is-the-metric/blob/0dffad637c18724f562f09760d8acd928f247a9d/0_2_compute_text_metrics/metrics/main.py) passes the dataset's whole text list, including the input itself. The numbers here are saved author outputs; their historical model, preprocessing and execution have not been independently authenticated.

| Cohort | Stories | Semantic distance | HBQ-RS | Raw type-token ratio |
|---|---:|---:|---:|---:|
| All-five | 28 | 0.400 | 0.712 | 0.781 |
| HBQ-numeric | 29 | 0.362 | 0.686 | 0.783 |

Values are Spearman correlations with the already-opened expert binary-criterion mean. Within plots, semantic distance agreed with that mean on 15 of 22 pairs and 16 of 23 pairs respectively; HBQ-RS and TTR agreed on 20/22 and 21/23 in both cohorts. There were no reference or prediction ties in these pair comparisons. Plot-weighted credits and all counts appear in [aggregate.json](aggregate.json).

`reproduce.py PRIVATE_FEATURES_PATH PUBLIC_DATA_DIR` writes the aggregate JSON to standard output. It checks the private input and public [texts](https://github.com/grmarco/the-reader-is-the-metric/blob/0dffad637c18724f562f09760d8acd928f247a9d/datasets/0_texts/ttcw_short_stories.json) and [metrics](https://github.com/grmarco/the-reader-is-the-metric/blob/0dffad637c18724f562f09760d8acd928f247a9d/datasets/1_metrics/ttcw_short_stories_metrics.json) against their recorded SHA-256 hashes; place the latter two in `PUBLIC_DATA_DIR` as `ttcw-texts.json` and `ttcw-metrics.json`. The private source and individual values are not distributed. Reproduction against the retained inputs was byte-identical to the aggregate.

Semantic distance is dissimilarity from this coupled reference collection, not a direct measure of literary originality or quality. The feature direction was fixed before this comparison, but the cohorts and reference ratings were previously examined. Their shared plots and assessors, differing model contexts, raw TTR's length dependence and unverified external metric execution limit interpretation. These results do not establish superiority, causality, independent confirmation, human validation, or promotion of a rubric. No new judgments or provider calls were made.
