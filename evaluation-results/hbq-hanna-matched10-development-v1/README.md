# HANNA matched-ten development comparison

On ten previously evaluated short stories, a fixed midpoint was closer to the
existing human ratings than either saved scalar evaluator under the descriptive
normalization below. This is a post-hoc development finding, not confirmation of
an improved or inferior rubric.

The planned selection had twelve stories in eight prompt groups. Ten completed
both scalar arms, covering seven groups; the two held cases were not replaced.
For each of six human dimensions, the analysis mapped the human 1–5 reference
mean to `(t - 1) / 4`, the CWR overall score to `s / 100`, and the compact
overall score to `(s - 1) / 4`. It averaged absolute error within each prompt
group, then weighted the seven groups and six dimensions equally. The fixed
midpoint was 0.5 for every story and dimension.

| Saved scalar or control | Normalized mean absolute error |
| --- | ---: |
| CWR overall | 0.262319 |
| Compact overall | 0.381944 |
| Fixed midpoint | 0.185516 |

The midpoint had lower error on each of the six dimensions in this cohort. It
does not rank or distinguish stories. The mapped overall model scores and
individual human dimensions measure different constructs, and the compact
prompt's finished-adult-fiction framing differs from CWR's stage-unspecified
framing. Linear rescaling is not calibration or proof of construct equivalence.

## Ranking across prompt-group means

The existing analysis also averaged model scores and human references within
each of the seven completed prompt groups and computed Spearman rank
correlation across those seven group means. These are group-level associations,
not within-prompt ranking or the item-weighted errors above. Ties use average
ranks. The midpoint has no correlation because its predictions are constant.

| Human reference dimension | CWR overall | Compact overall |
| --- | ---: | ---: |
| Coherence | −0.180 | 0.000 |
| Complexity | −0.436 | −0.208 |
| Empathy | −0.432 | −0.206 |
| Engagement | −0.631 | −0.618 |
| Relevance | −0.252 | −0.618 |
| Surprise | −0.631 | −0.618 |

All six saved CWR associations were negative; compact was zero or negative.
The six dimensions share the same small set of groups and readers, so they are
not independent replications. These exploratory estimates have no confidence
interval here, and neither their direction nor the pointwise differences
establishes a population effect, accuracy ranking, or a cause. The underlying
overall judgments and human dimensions have different constructs and framing.
`group-rank.json` and `project_group_rank.py` retain the six aggregate rows and
source hash. To regenerate them, run `python project_group_rank.py --source
<retained-completed-analysis-v1.json>` with the authorized retained source.
This projects existing results without opening stories or individual ratings;
it does not recompute or authenticate the original model judgments.

## Native score distributions

On their native scales, all ten CWR values were distinct, ranging from 5.5431
to 39.9209 on 0–100; none was within 5% of either endpoint. Nine of the ten
compact scores were exactly 1 on a 1–5 scale, with one score of 2; 36 of the
45 unordered story pairs tied. These item and pair counts are descriptive and
not independent observations. The floor and tie comparisons are not adjusted for
differences in scale resolution or task framing.

The data and references were already exposed, the cohort is small and selected
by availability, and missingness is not random. Groups and raters are shared.
These facts preclude population, causal, independent-confirmation or promotion
claims. Neither this projection nor the retained aggregate inputs independently
authenticates backend/provider execution. Original held requests remain held.

`aggregate.json` contains only counts, aggregate errors and distributions.
`project.py` regenerates it from two retained private aggregate files, whose
SHA-256 commitments are in the output. For an authorized holder of those inputs:

```text
python project.py --midpoint <retained-midpoint-aggregate.json> --distribution <retained-distribution-aggregate.json>
```

The projection checks the input hashes and cohort bindings. It does not
reproduce the underlying scoring, read stories or individual ratings, or make
model calls. The private input aggregates are not published in this package.
