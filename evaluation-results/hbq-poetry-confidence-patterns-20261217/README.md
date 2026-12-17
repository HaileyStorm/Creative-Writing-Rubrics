# Poetry imagery confidence within matching verdicts

This post-hoc analysis asks whether saved judge confidence distinguishes poems that received the **same six rubric verdicts**, and whether the signal is concentrated in the two imagery leaves. It reuses the 27-poem [reader-imagery study](../hbq-poetry-sensory-reader-20261216/README.md), with its already opened behavioral reader means and frozen model results. It does not add model judgments or human ratings.

The three exact verdict patterns contain 19, 7 and 1 poems. The first two contribute **192 pairs**, all with distinct reader means. A stricter subset also requires the same poem type, leaving **90 pairs**. Ordering credit is the fraction of pairs ordered in the same direction as the reader mean, with half credit for a model tie.

| Saved predictor | Same verdicts: agree / tie / oppose | Credit | Same verdicts and type: agree / tie / oppose | Credit |
| --- | ---: | ---: | ---: | ---: |
| Two imagery leaves, confidence projection | 129 / 12 / 51 | 0.703 | 59 / 7 / 24 | 0.694 |
| Other four leaves, confidence projection | 105 / 0 / 87 | 0.547 | 48 / 0 / 42 | 0.533 |
| All six leaves, confidence projection | 116 / 2 / 74 | 0.609 | 51 / 0 / 39 | 0.567 |
| Direct vividness | 83 / 59 / 50 | 0.586 | 42 / 27 / 21 | 0.617 |
| Word count | 100 / 27 / 65 | 0.591 | 49 / 11 / 30 | 0.606 |
| Canonical six-leaf score | 0 / 192 / 0 | 0.500 | 0 / 90 / 0 | 0.500 |

The imagery confidence projection weights YES by reported confidence and NO by one minus confidence, with each assessed leaf's saved weight; NOT_APPLICABLE and CANNOT_ASSESS are excluded. The other-four comparator includes figurative language and is not purely unrelated to imagery. Identical verdicts do not imply identical evidence, attention or model reasoning. The canonical score ties every pair by construction in this subset. These same-verdict numbers do not replace the full-cohort scores.

A paired 4,000-draw poem bootstrap, holding the observed reader means and pair eligibility fixed, yields the following descriptive 95% percentile intervals for imagery confidence minus the comparator. In the narrower subset, eligibility fixes **both** the verdict pattern and poem type.

| Comparator | Same verdicts | Same verdicts and type |
| --- | ---: | ---: |
| Other-four confidence | [−0.038, +0.341] | [−0.071, +0.377] |
| Direct vividness | [−0.013, +0.252] | [−0.069, +0.241] |
| Word count | [−0.061, +0.281] | [−0.123, +0.286] |

The intervals all include zero. They resample poems, not readers, and are conditional on the observed reader means. This selected, previously exposed development panel shares poems and readers across pairs. The comparison was chosen after inspecting earlier results; it is a promising direction for a **prospective** test, not evidence of a causal mechanism, a calibrated score, or independent confirmation. It does not change the failed prespecified sensory-specificity screen or justify changing the canonical rubric.

[Aggregate and source commitments](aggregate.json) and [reproducer](analyze.py) contain no poem text, individual predictions or ratings. Reproduction requires the private retained study inputs and admitted result files:

```powershell
python analyze.py --study-dir <private-study-directory> --live-dir <private-live-directory> --output <new-output.json>
```

The reproducer checks the retained predictions, reader means and per-case admission, score and verdict bindings. An independent recount of the already opened inputs matched the pair partitions and method counts. No provider request or new reference was used.
