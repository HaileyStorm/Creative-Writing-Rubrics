# StoryFeedback: simple specificity baselines on matched pairs

This exploratory development analysis sets a simple reference for a possible evaluation of CWR's critique questions. It does not contain CWR predictions. Existing [StoryFeedback](https://github.com/google-deepmind/igen/tree/c4a89ac6d8803df461be3a306868604b340dfb96) human ratings assess the generated feedback, not the quality of the story or a new critique. The [original paper](https://aclanthology.org/2025.acl-long.1254/) defines specificity as whether feedback is specific to the story, regardless of accuracy or helpfulness. CWR's evidence criterion asks a different, stronger question and should not be presented as the same construct.

From the released data we selected pairs under the same story, corruption, one-sentence prompt, and zero-shot condition, with two different generating model labels. We excluded the README's example story 209 and retained one deterministically selected pair per seed story: 21 pairs. Among these, five pairs lack at least one specificity aggregate and six more have equal human aggregates. For the ten remaining pairs:

| Baseline | Concordant | Tied | Discordant | Credit, ties half |
|---|---:|---:|---:|---:|
| Longer feedback | 6 | 2 | 2 | 0.70 |
| Higher fraction of feedback trigrams found in story | 3 | 7 | 0 | 0.65 |

The lexical baseline uses unique case-folded ASCII word trigrams; it is our deliberately simple proxy, not the paper's metric. These are ten selected, non-tied human-reference comparisons, not ten independent annotators. Missingness and ties can change the interpretation; no population inference, independent confirmation, CWR performance, or model superiority follows. The data and some examples and aggregate results were previously exposed. The human rating rows were decoded in memory for source inventory before the plan was selected, but numerical values were not selected or used for that plan. The original paper discusses the subjectivity of feedback and the limitations of induced story corruption.

To reproduce, download `data.zip` from the pinned repository commit into this directory and check SHA-256 `2f4bba59a6bd85a26607f33a855a7d1aaedff1db6901e09b73712c4e9e2fbcfd`. Run `python freeze_matched_feedback_v1.py` then `python specificity_baselines_v1.py`; both create their outputs exclusively and verify the archive and plan hashes. The first output contains source identifiers and hashes, and the second contains only aggregate metrics. Do not commit the downloaded archive, generated plan, raw text, or individual ratings without an appropriate rights and privacy review. The repository declares its non-code materials CC BY 4.0; cite Rashkin, Clark, Huot and Lapata (ACL 2025) and preserve the source attribution. This analysis relies on the released records; it cannot independently prove the original annotator display or the annotators' professional expertise.

## Reference coverage and extremes

The table describes the released human-rating aggregates for the same 42 feedback records, not separate annotators. Min and max are exact 0 and 1; interior values lie strictly between them. Missing values include questions not answered on the annotation path and are not treated as zero.

| Dimension | Records at 0 / interior / 1 / missing | Pairs different / tied / missing |
|---|---:|---:|
| Specificity | 5 / 13 / 19 / 5 | 10 / 6 / 5 |
| Correctness | 2 / 17 / 18 / 5 | 11 / 5 / 5 |
| Error detection | 7 / 15 / 15 / 5 | 9 / 7 / 5 |
| Relevance | 8 / 17 / 3 / 14 | 8 / 4 / 9 |
| Perfect-as-is agreement | 0 / 2 / 0 / 40 | 0 / 0 / 21 |

In this selected sample there is no pair with two available perfect-as-is agreement aggregates. Relevance was evaluated with the uncorrupted story, which the proposed CWR judge inputs do not include; it is therefore not a same-information comparison. Ties, missingness, and selection limit discrimination, and these results do not establish reliability, a population ceiling, or CWR alignment. Run `python reference_distributions_v1.py` after the frozen plan is generated to reproduce the aggregate-only `reference-distributions-v1.json`.

## Experimental construct-matched question

The existing CWR grounded-claim criterion and the human specificity question are not equivalent: an incorrect suggestion can nevertheless be specific to a story. For development research we prepared [a separate one-question experimental module](experimental-specificity-module-v4.json) and [bundle](experimental-specificity-bundle-v4.json) that ask about story specificity independently of correctness or helpfulness. They are research artifacts, not registered presets or changes to the canonical rubric. Their binary YES/NO is not a validated overall feedback-quality score; no suggestion is NOT_APPLICABLE and insufficient information is CANNOT_ASSESS. A single model judgment also differs from an aggregate of human annotators.

The module and bundle passed the repository schemas, selector admission and compilation. The new question was rendered offline for the same 42 selected feedback/story inputs, with 42 distinct prompt hashes and no model calls. Inputs exclude human ratings and uncorrupted reference stories. This is a prior-exposed development design, not a preregistered or independent confirmation; it has no CWR results yet. The original eight-question condition remains a separate comparison, not a substitute for the matched question. Different question sets and prompt identifiers make it a comparison of complete judging conditions rather than a clean isolated wording intervention.

For a later matched analysis, use the frozen same-story pairs with both human specificity means present and unequal, award half credit to a judge tie, and report missing, failed, NOT_APPLICABLE and CANNOT_ASSESS results separately. The prior human-only coverage is ten different, six tied and five incomplete pairs; candidate coverage is unknown. Compare the same eligible pairs with the reported length and lexical baselines. No inference of human validation, causation or model superiority follows from preparation alone. The experimental files are standalone JSON objects: a caller must explicitly load the module and bundle, and should not add them to the default registry or overwrite any historical run.
