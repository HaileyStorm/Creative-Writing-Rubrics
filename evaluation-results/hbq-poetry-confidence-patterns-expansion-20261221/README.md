# Poetry imagery confidence within matching verdicts: 28-poem expansion

This post-hoc analysis asks whether the same-verdict confidence pattern seen on
the earlier [27-poem on006648 panel](../hbq-poetry-confidence-patterns-20261217/README.md)
appears on the already exposed [28-poem imagery expansion](../hbq-poetry-imagery-expansion-20261221/README.md).
It reuses the saved six-leaf verdicts, self-reported confidences, direct
vividness scores, word counts and reader means. No new model judgment or human
rating was collected.

The published expansion report recorded the six-leaf CWR image score at the
exact ceiling on 27 of 28 poems. The saved verdicts form three patterns of
**17, 10 and 1 poems**. The two ceiling patterns contain 27 poems and 181
possible within-pattern pairs; one reader tie leaves **180 strict pairs**. The
canonical score ties all 180 by construction.

## Same-verdict comparisons

Ordering credit awards 1 for agreement, 0.5 for a model tie and 0 for
opposition; reader ties are excluded. The confidence projections weight YES by
reported confidence and NO by one minus confidence, using each assessed leaf's
saved weight. `NOT_APPLICABLE` and `CANNOT_ASSESS` are excluded.

| Saved predictor | Same verdicts: agree / tie / oppose | Credit | Same verdicts and type: agree / tie / oppose | Credit |
| --- | ---: | ---: | ---: | ---: |
| Two imagery leaves, confidence | 103 / 13 / 64 | **0.6083** | 48 / 4 / 32 | **0.5952** |
| All six leaves, confidence | 106 / 0 / 74 | 0.5889 | 48 / 0 / 36 | 0.5714 |
| Other four leaves, confidence | 99 / 0 / 81 | 0.5500 | 45 / 0 / 39 | 0.5357 |
| Direct vividness | 79 / 50 / 51 | 0.5778 | 37 / 25 / 22 | 0.5893 |
| Word count | 89 / 21 / 70 | 0.5528 | 44 / 13 / 27 | 0.6012 |
| Canonical six-leaf score | 0 / 180 / 0 | 0.5000 | 0 / 84 / 0 | 0.5000 |

The same-type subset has 84 strict pairs and no reader ties. A paired
4,000-draw poem bootstrap holding the observed reader means and same-pattern
eligibility fixed gives descriptive 95% intervals for imagery confidence minus
direct `[-0.118, +0.171]` and minus words `[-0.179, +0.294]` on the 180
same-pattern pairs. On the 84 same-type pairs those intervals are `[-0.208,
+0.209]` and `[-0.273, +0.283]`. All intervals include zero.

The earlier 27-poem panel gave imagery confidence `0.7031` versus direct
`0.5859` on 192 same-pattern pairs. The corresponding 28-poem values are
`0.6083` versus `0.5778`: the point advantage fell from `+0.1172` to `+0.0306`
and does not strongly replicate on this separate item set from the same source
and reader pool.

## Full-cohort cross-check and decomposition

Across all 377 strict reader-mean pairs, the saved data reproduce the published
confidence-secondary full-cohort values: canonical `0.5119`, all-six confidence
`0.5915`, direct vividness `0.5650` and word count `0.5411`. The post-hoc
two-imagery-leaf confidence projection scores `0.6101`, with 32 ties; its
conditional interval versus direct is `[-0.063, +0.150]`, which includes zero.
That leaf selection was informed by the earlier 27-poem result and was not the
pre-specified secondary projection.

The 180 same-pattern and 197 cross-pattern strict pairs give imagery-confidence
credits of `0.6083` and `0.6117`, versus `0.5778` and `0.5533` for direct. The
post-hoc imagery-confidence signal is therefore not confined to splitting
canonical ties within identical verdict patterns, although both subset
comparisons remain small and uncertain.

## Limits and decision

This is a post-hoc analysis of an already exposed same-source development
panel. The two imagery leaves were selected after earlier results; confidence
is self-reported and uncalibrated; same verdicts do not establish equal
evidence or control what the model considered; the other-four comparator
includes figurative language and may also measure imagery; and reader means
are fixed while poems and readers recur across pairs.

The attenuated same-verdict result does not support changing canonical scoring
or promoting a confidence-based rule. A prospective, frozen comparison on an
independent suitable cohort would be needed before any such claim.

[Aggregate](aggregate.json) (SHA-256
`f822f63fcf9cdae9742beac741c0b61a854daee7f1d5b6dc41e79778bc3b1ea8`) contains
aggregate counts, hashes, interval estimates and limitations only. Reproduction
requires the retained private prediction freeze, reader means and native-score
outputs, which are not published:

```text
python evaluation-results/hbq-poetry-confidence-patterns-expansion-20261221/analyze.py --study-dir <private-study-directory> --live-dir <private-live-v1-directory> --output <new-output.json>
```
