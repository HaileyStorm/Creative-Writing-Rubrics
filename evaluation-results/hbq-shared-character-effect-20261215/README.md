# Effect-domain diagnostic on Shared-Character stories

On this previously analyzed 12-story development panel, the effect domain
ranked reader interestingness **less** accurately than the full CWR score.
This does not support a general switch to effect-only scoring: a prior
[PsychDepth analysis](../hbq-psychdepth-domain-dimensions-20261215/README.md)
had shown the opposite directional pattern on several reader dimensions.
Neither result establishes which score would generalize to a new population.

All methods below use the same 12 selected stories and the same strict pairs
of reader means for each dimension. There were 66 possible pairs; reader
ties are excluded. A model ordering earns 1 for agreement, 0 for opposition
and 0.5 for a model tie. The direct evaluator was asked for each dimension;
the overall and effect scores are unchanged across dimensions.

| Reader dimension | Strict pairs | Full CWR | Effect domain | Direct | Word count |
| --- | ---: | ---: | ---: | ---: | ---: |
| Interestingness | 63 | 0.7302 | 0.6111 | 0.6349 | 0.5556 |
| Storyness | 65 | 0.7077 | 0.5615 | 0.7615 | 0.5077 |
| Fluency | 63 | 0.7460 | 0.6270 | 0.6190 | 0.4603 |
| Consistency | 66 | 0.7879 | 0.6742 | 0.7652 | 0.5455 |
| Clarity | 65 | 0.7385 | 0.6231 | 0.7769 | 0.5846 |
| Meaning | 64 | 0.6875 | 0.6016 | 0.7266 | 0.5625 |

For interestingness the effect domain matched 38 pairs, tied one and opposed
24; overall matched 46, tied none and opposed 17. The difference in credit is
−0.1190. A 10,000-draw paired bootstrap of stories gave a conditional 95%
percentile interval of −0.2982 to +0.0169; it does not account for readers,
selection or other sources of uncertainty. Pair observations share stories.

The effect score is the effect domain's saved observed points divided by its
nominal points. It omits overall penalties and is calculated from the **same**
full-rubric verdicts as the overall score, so it is not a new judgment, a
standalone effect-only prompt or a test of a changed weighting policy.
Applicability and assessed-question mix can differ across stories.

The selected panel contains nine modified stories out of twelve and is not a
population sample or a matched corruption experiment. Reader identities,
exact presentation, prior exposure and model pretraining are uncertain. The
six axes were examined after this panel and the PsychDepth results had been
opened. The result is a small post-hoc diagnostic, not independent
confirmation, a causal explanation or a basis to promote a scoring change.
The [original matched study](../shared-character-matched-development-v1/REPORT.md)
describes the inputs and evaluator conditions.

[aggregate.json](aggregate.json) provides outcome partitions, all six axes
and the bootstrap. [analyze.py](analyze.py) binds the prior prediction freeze,
case seals, score files and selected reference identities; it reconstructs
the previously reported overall, direct and length pair counts before adding
the effect projection. It requires the separately retained private study tree
as a sibling directory and does not publish stories or individual ratings.
It does not replay the historical native requests or authenticate the backend.
