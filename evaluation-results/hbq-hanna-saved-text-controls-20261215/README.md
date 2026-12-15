# HANNA: text controls on ten saved stories

On this small, previously examined sample, a simple length control agreed with readers more often than either saved CWR score across stories. **The result is descriptive and does not establish that longer stories are better.** The sample spans different prompts and generators; these comparisons reuse the same ten stories and readers many times.

The [existing matched study](../hbq-hanna-matched10-development-v1/README.md) completed 10 of 12 planned stories from seven of eight prompt groups. We joined each story by its exact SHA-256 text hash to a separate published HANNA text inventory and then to its saved adjacent-sentence embedding-similarity feature. Each match was unique, and metric and text IDs and indices agreed. We also calculated length and type-token ratio directly from the matched text using case-folded Unicode word tokens. Higher values were treated as better for all three controls. CWR and compact scores are the previously saved judgments; all methods differ in construct and context.

The human composite is the equal-weight mean of six reader-rating dimensions. For each pair with different human scores, an agreeing order receives 1, a model tie 0.5, and an opposing order 0. Human ties are excluded. The coherence reference is the original separate reader coherence dimension.

| Method | Composite: 43 strict pairs of 45 | Coherence: 39 strict pairs of 45 |
| --- | ---: | ---: |
| CWR | 0.2558 | 0.2564 |
| Compact rubric | 0.3953 | 0.3974 |
| Longer text | 0.8023 | 0.9103 |
| Type-token ratio | 0.4186 | 0.2564 |
| Adjacent-sentence similarity | 0.4186 | 0.4872 |

For the **two strict same-prompt pairs** available under each reference, composite credit was CWR 0.50, compact 0.25, length 0.50, type-token ratio 0.50 and similarity 0.00. Coherence credit was respectively 0.50, 0.25, 1.00, 0.00 and 0.50. One other same-prompt pair tied on each reference. Two pairs cannot support a useful ranking of the methods.

Across the ten stories, CWR had no exact floors or ceilings and three scores in the lowest 10% of its 0–100 range. Compact had nine exact floors and no ceilings on 1–5. Neither reader composite nor reader coherence reached or approached either endpoint of 1–5. The length control ranged from 44 to 386 word tokens; type-token ratio is length-sensitive. The text controls have no comparable declared bounded scale. Detailed agreement, ties, Spearman correlations and endpoints are in [aggregate.json](aggregate.json).

This is an availability-selected, exposed development sample, with two held stories missing. Pairs are not independent: the same stories, prompts and readers recur. The source similarity feature's computation was not independently replayed, and identical text does not prove identical presentation. Reader means and the six-dimension composite do not measure the same construct as each method. No provider call or new human rating was made, and no rubric or failed request was changed. No confidence interval or population superiority is claimed for ten dependent stories.

The [reproducer](analyze.py) requires the separately retained private visualization root and pinned original research files: `python -B analyze.py --visualization-root ROOT --output NEW_FILE.json`. It checks saved study, reference, score and text/feature hashes and emits aggregate results only. Public files alone do not independently reproduce the private-source joins or authenticate historical provider execution. The text and feature inventory are from [The Reader is the Metric](https://github.com/grmarco/the-reader-is-the-metric), and the underlying human reference is [HANNA](https://github.com/dig-team/hanna-benchmark-asg).
