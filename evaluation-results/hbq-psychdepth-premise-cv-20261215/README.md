# PsychDepth: a held-out-premise check on CWR domain selection

Selecting the best CWR domain on other premises produces mixed results on the omitted premise. The apparent advantage of the effect domain on the full development panel is not sufficient evidence for changing CWR's overall score.

The source is the same exposed development panel as the [domain-by-dimension diagnostic](../hbq-psychdepth-domain-dimensions-20261215/): 51 of 61 planned stories, 110 of 158 within-premise pairs, ten premises and five recurring readers (550 reader-pair slots for each dimension). Credit is one for matching directions, zero for opposite directions and one half when either side ties. Each premise and each reader have equal weight. These are descriptive within-premise rankings against scalar reader scores, not direct paired votes.

For each omitted premise, the dimension-specific selector chooses the best of nine CWR domains on the other nine premises for that reader dimension. A shared selector chooses one domain by averaging its training credit across all five dimensions. Ties are resolved alphabetically. The selected domain is then evaluated on the omitted premise. The baseline overall and PDS values are computed on the same folds and reader slots. The effect column uses the same fixed effect-domain score that was highlighted after inspecting this panel, so it is an optimistic, post-hoc reference, not a prospective comparator.

| Reader dimension | Overall CWR | PDS | Full-panel effect, post hoc | Held-out selected, per dimension | Held-out selected, shared |
| --- | ---: | ---: | ---: | ---: | ---: |
| Authenticity | 0.5310 | 0.5237 | 0.5847 | 0.5380 | 0.5140 |
| Empathy | 0.5303 | 0.5697 | 0.5973 | 0.5547 | 0.5367 |
| Engagement | 0.5287 | 0.5067 | 0.6070 | 0.5917 | 0.5423 |
| Emotion provoked | 0.5113 | 0.5237 | 0.5620 | 0.4810 | 0.5113 |
| Narrative complexity | 0.5133 | 0.5777 | 0.5650 | 0.4717 | 0.5203 |

The shared selector chose effect in eight of ten folds, character in one and movement in one. The dimension-specific selector chose effect in six to nine folds depending on dimension. Selected scores are lower than the post-hoc fixed-effect score for every dimension; they beat overall on three dimensions, lose on two, and beat PDS on two dimensions. These are not independent wins: selection rules were designed after the underlying panel and domain comparisons were inspected.

The same five readers recur in both training and held-out folds, the nine-premise training sets overlap, and pair slots share stories. Ten held-out premises do not establish population performance. The sources have missing planned stories; domain observed points are normalized by nominal points, can have different applicability, omit overall penalties, and reuse the original full-bank verdicts. PDS and CWR also differ in prompt and construct. This is neither a new model judgment nor evidence that the observed difference has a particular causal source, is statistically reliable, or justifies promotion. A promising candidate still needs a predeclared test on genuinely unused references.

[aggregate.json](aggregate.json) records all results and fold-selection counts. The aggregate-only [analyze.py](analyze.py) reproduces the calculation from the separately retained, hash-pinned private inputs using `python -B analyze.py --visual-root <retained-visualization-root> --output <new-output.json>`. It hashes the reference source as bytes, then decodes rating rows only for the already-exposed 51 selected story identities. It publishes neither individual texts nor ratings. The original source analysis and its five-dimension comparison remain unchanged.
