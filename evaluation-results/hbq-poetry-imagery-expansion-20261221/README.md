# Poetry imagery expansion: 28-poem development follow-up

On 28 further on006648 poems, direct vividness earned higher reader-mean order
credit than the six-leaf CWR image score and narrowly met the pre-specified
primary development screen. A pre-specified confidence-projection sensitivity
also met its secondary screen. Both results remain exposed same-source
development: every interval includes zero, the earlier 27-poem study and reader
pool were already known, and no default promotion or independent confirmation
follows.

The study scored all 28 selected poems with the same current-account Sol/high,
tools-off conditions for two arms: the existing six-question poetry
image/language projection and a direct 1-7 vividness judgment. Whitespace word
count was an offline control. Predictions were receipt-replayed and frozen
before selected reader imagery values were opened. The reader reference has
1,384 valid ratings, 47-51 valid readers per complete poem, and 44 missing
expected reader rows. Of 378 possible poem pairs, one reader-mean tie leaves
377 strict pairs.

| Method | Agree | Model tie | Reverse | Ordering credit |
| --- | ---: | ---: | ---: | ---: |
| Six-leaf CWR image score | 18 | 350 | 9 | 0.5119 |
| Direct vividness | 161 | 104 | 112 | 0.5650 |
| Word count | 182 | 44 | 151 | 0.5411 |

Direct-minus-CWR ordering credit was `+0.0531`; direct-minus-word-count was
`+0.0239`. The pre-specified screen required at least 20 common poems and 100
strict pairs, direct at least `+0.05` above CWR, and direct no worse than word
count; it returned `pass`. A 2,000-draw joint poem-and-reader bootstrap (seed
20261217) gave conditional 95% percentile intervals of `[-0.0642, +0.1722]`
for direct minus CWR and `[-0.1712, +0.2090]` for direct minus words, with zero
undefined draws. The CWR image score was at its exact ceiling on 27 of 28
poems, had no floor observations, and tied on 350 of 377 strict pairs; direct
vividness had no exact floor or ceiling observations.

## Confidence sensitivity

Using only the saved leaf verdicts and self-reported confidences, the
confidence projection scored `0.5915` (223 agree, 0 model ties, 154 oppose).
It exceeded the canonical image score by `+0.0796`, direct vividness by
`+0.0265`, and word count by `+0.0504`, meeting the pre-specified secondary
screen. A 4,000-draw poem bootstrap holding reader means fixed (seed 20261217)
gave 95% percentile intervals of `[-0.0361, +0.1978]` against canonical,
`[-0.1191, +0.1643]` against direct, and `[-0.1341, +0.2329]` against words;
all 4,000 draws were valid, and every interval includes zero. Self-reported
confidence is not calibrated and this six-leaf projection is not a full-rubric
score.

A later [post-hoc same-verdict sensitivity](../hbq-poetry-confidence-patterns-expansion-20261221/README.md)
found three saved verdict patterns of 17, 10 and 1 poems. Within the 180 strict
same-pattern pairs, the two-imagery-leaf confidence projection scored `0.6083`
versus `0.5778` for direct vividness and `0.5528` for word count, with a
bootstrap interval including zero. That advantage is smaller than the earlier
27-poem same-pattern result and does not support promotion or a scoring change.

## Condition and limits

The global instruction wrapper changed after the study was frozen: the
executed instruction hash is `1f7bd2e2a34438f53f37ee0d4d8707a5b16cd9393465ab7fdf17fbc2b6d58e40`,
not the frozen plan pin `6678ade33c4f70af98973dd01c5f0e88b2cba8b21cc2c4aa17cba520fd330d36`.
The retained 0.165.0 executable and unchanged study prompts and schema were
used; the versioned freeze and analysis scripts preserve the original logic
and record both condition hashes in the aggregate. The executed condition is a
real difference from the frozen plan and from the earlier 27-poem study.

This is a selected follow-up on an already studied source and reader pool, not
an independent confirmation cohort. The six-leaf image score is not the full
CWR rubric, and the two arms measure different constructs. Earlier outcomes,
source examples, and presentation details were exposed. Reader uncertainty,
model uncertainty and selection are not jointly calibrated by the conditional
intervals. Individual poems, model responses and reader ratings remain private.

[Primary aggregate](aggregate.json) (SHA-256
`0d404c722c1f21fa2b92ef762d9085986419f9150d3a9c75a1e63744d4353ca1`) and
[confidence supplement](confidence-secondary.json) (SHA-256
`789182f5f8bba1b44095a026791957416a0b4b35744b00fb0e4c8650f5abde44`) contain
aggregate counts, hashes, intervals and limitations only. Reproducing them
requires the retained private predictions and pinned source inputs, which are
not included here.
