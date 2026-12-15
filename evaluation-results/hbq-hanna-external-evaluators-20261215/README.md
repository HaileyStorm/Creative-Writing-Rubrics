# HANNA: saved external evaluators on two matched pairs

This post-hoc comparison adds six previously saved pairwise evaluators to the existing HANNA development panel. **Only two strict-reference pairs are available.** The numbers are descriptive counts, not a meaningful ranking or evidence of general superiority.

The prior CWR/compact study completed 10 of 12 planned stories across seven of eight prompt groups; three of those groups contain two completed stories each. For the same three prompt/model pairs, the [HANNA-LLMEval data](https://huggingface.co/datasets/bay-calibration-llm-evaluators/hanna-annotated-latest/raw/main/README.md) supplied six saved evaluator labels per pair. One pair tied on the equal-weight mean of the six original human-rating dimensions and is excluded, leaving **2/3 pairs** from four stories. CWR and compact are existing scalar judgments; the external methods are GPT-3.5 and Gemini pairwise judgments. They differ in model, prompt, presentation and output scale.

| Method | Agree / tie / opposite | Half-tie credit |
| --- | ---: | ---: |
| CWR | 1 / 0 / 1 | 0.50 |
| Compact | 0 / 1 / 1 | 0.25 |
| Gemini score-only | 1 / 0 / 1 | 0.50 |
| Gemini analyze-rate | 1 / 0 / 1 | 0.50 |
| Gemini rate-explain | 2 / 0 / 0 | 1.00 |
| GPT-3.5, bare dataset worker label | 1 / 0 / 1 | 0.50 |
| GPT-3.5 analyze-rate | 2 / 0 / 0 | 1.00 |
| GPT-3.5 rate-explain | 2 / 0 / 0 | 1.00 |

The external records contain binary winners. Their authors describe evaluating both orders and randomly selecting a winner when summed model scores tie; these labels therefore cannot report the model's underlying tie rate. Their human direction agrees with the original six-dimension composite on both strict pairs. The excluded human-composite tie was not reclassified by its binary external label.

On the four strict-pair stories, CWR has 0 exact floors, 1 near floor, 0 exact ceilings and 0 near ceilings on 0–100. Compact has 3 exact and near floors and 0 exact or near ceilings on 1–5. Near endpoints are the inclusive outer 10% of each stated range. Pairwise binary winners have no comparable scalar floor or ceiling. Uncertainty is substantial but cannot be characterized usefully from two dependent pairs; no confidence interval or population claim is offered.

The 18 source rows were located with a bounded search of the three previously selected prompt/generator combinations, decoding outcome fields only for exact matches. In the pinned original HANNA source, each of the six selected prompt/generator combinations maps to one story ID, and the source story and prompt hashes match the retained CWR study. The external data do not themselves contain the story texts in these records, so their exact presented text and native execution cannot be independently authenticated by this join. The source dataset includes human-generated stories although the authors' paper describes excluding them in one experiment; our three selected pairs use generated stories. Six dimensions and three raters per story do not make the two pairs independent observations, and the compared constructs are not identical. The source, stories and reader values had prior exposure. This is not independent confirmation or a reason to promote a score.

[Aggregate](aggregate.json) contains no individual stories, identifiers, predictions or human ratings. With the separately retained private visualization root, `python -B analyze.py --visualization-root ROOT --output NEW_FILE.json` reproduces it after checking the retained source, selected-reference and score bindings. The public files alone cannot reproduce the study or authenticate the external evaluator calls. No new provider request was made for this comparison.

A separate [matched text-control comparison](../hbq-hanna-saved-text-controls-20261215/README.md) adds length, type-token ratio and saved adjacent-sentence similarity on the ten-story panel.

Sources: [Gao et al., methods and appendix](https://arxiv.org/html/2411.04424) and [HANNA-LLMEval data card](https://huggingface.co/datasets/bay-calibration-llm-evaluators/hanna-annotated-latest/raw/main/README.md); [prior matched CWR panel](../hbq-hanna-matched10-development-v1/README.md).
