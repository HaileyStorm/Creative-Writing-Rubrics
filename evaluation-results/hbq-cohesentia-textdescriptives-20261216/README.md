# Sentence-similarity controls on the CoheSentia test panel

This post-hoc comparison adds two published, non-generative coherence features to the existing 49-story CoheSentia result. It does not alter or promote CWR. The external project used TextDescriptives with spaCy `en_core_web_sm`: first-order similarity compares adjacent sentences; second-order similarity compares sentences two apart. Larger values predict greater human-rated coherence. We did not train or use the external project's random forest.

Every one of the 49 previously evaluated texts uniquely matched the external project's preprocessed transcript. Its preprocessing truncates at the final sentence-ending punctuation or quotation mark: 46 texts were unchanged by that truncation and three were shortened. The external features additionally use its text-cleaning procedure; CWR and the direct judge received the original texts, with titles. Therefore these are matched stories, not identical-input evaluations. The external scores were reused, not independently recomputed; their implementation and model choice matter. The project was computed on the combined public corpus, and the source benchmark and reference ratings were already exposed when this comparison was chosen. The source transcript and feature CSVs were parsed transiently in full, including reference-score columns outside these 49 cases; those other values were not deliberately inspected, retained or used. This is a development comparison, not independent confirmation, and the other source records should not be represented as never programmatically decoded.

Pair credit is the proportion of strict-reference story pairs ordered correctly, giving a predicted tie half credit. Human-tied pairs are excluded. Both systems use the same 49 stories and the same saved human consensus. Scores are not percentages of people agreeing and these pairwise comparisons are dependent.

| Method | Holistic: 815 strict pairs | Incremental: 754 strict pairs |
| --- | ---: | ---: |
| CWR canonical | 0.853 | 0.864 |
| CWR confidence projection | 0.902 | 0.893 |
| Direct model judgment | 0.914 | 0.914 |
| Word count | 0.579 | 0.575 |
| Adjacent sentence similarity | 0.474 | 0.385 |
| Two-sentence-gap similarity | 0.535 | 0.475 |

For holistic ratings, the first and second similarity methods had 386/429 and 436/379 correct/wrong strict pairs respectively, with no predicted ties. Against the direct judge, their differences were −0.440 and −0.379; 3,000-draw paired story-bootstrap 95% intervals were [−0.597, −0.298] and [−0.507, −0.260]. The bootstrap is conditional on this panel and does not establish general performance. There were 361 tied holistic human-reference pairs and 422 tied incremental pairs. Full method counts and incremental intervals are in `aggregate.json`.

These are simple lexical-semantic controls, not a test of every dedicated coherence model. The source's `en_core_web_sm` selection, input cleanup, possible earlier model-training exposure, common annotators, limited story form, post-hoc choice and reference uncertainty constrain conclusions. Similarity is not a full writing-quality measure. No individual story, human rating or model output is published here.

Sources: [CoheSentia paper](https://aclanthology.org/2023.emnlp-main.324/); [external project at its recorded revision](https://github.com/emilia-cichocki/Final_Project_LING_430/tree/180ab68f2692f1d3f972f14fd50e1a74e68185f3); [prior CWR panel](../hbq-cohesentia-coherence-20261215/README.md). The external source `processed_data/transcripts.csv` Git blob is `b8f493ec93c8c8d3f4a7fd6893c78f5e7b711896` and `linguistic_features/text_description_ordered.csv` is `0d2ce0a74f26eaa57599e3d872655b0662141a01`. Its raw feature-file text matched its formatted transcript text at all 1,539 indices. The author repository did not declare a license; this report includes only aggregate results, not its data or code.

Reproduction requires the public external source files and locally retained 49-story CWR input, prediction and human-reference files; individual records are deliberately not distributed. `reproduce.py` verifies external Git blob IDs and hashes of the three retained source files, matches by the source truncation rule, checks unique identities and emits aggregates only. It accepts a projected-input mode to check the same calculation when full source data is unavailable. The fixed seed is 20261216.
