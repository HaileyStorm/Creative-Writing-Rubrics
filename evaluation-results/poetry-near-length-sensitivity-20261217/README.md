# Poetry imagery: near-length sensitivity

On three already-evaluated poetry panels, direct vividness or imagery scores ordered reader means better than CWR and word count on pairs within 10% of one another in length. The differences were descriptive. Only the Chaudhuri panel had conditional bootstrap intervals above zero for both comparisons. The other two panels do not establish an advantage.

The analysis uses frozen word counts and keeps a pair when `10 × longer ≤ 11 × shorter` (the longer poem is at most 10% longer than the shorter). This rule was fixed for the retrospective analysis; it was not the original studies’ screen. Reader-mean ties are excluded. Method orderings earn one for agreement, half for a tie, and zero for reversal. Full-panel partitions were checked against the three saved historical aggregates before restricting pairs. The one full-panel reader tie, in Chaudhuri, was outside the length window.

| Panel | Poems | Strict pairs, full → near | Exactly same length, near | CWR, full → near | Direct, full → near | Words, full → near | Sensory, full → near |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Chaudhuri vividness | 25 | 299 → 52 | 5 | .4548 → .4519 | .7425 → .7019 | .7107 → .4519 | — |
| on006648 vividness | 27 | 351 → 61 | 47 | .5342 → .5000 | .6097 → .6311 | .5399 → .4180 | .5399 → .5492 |
| Porter–Machery imagery | 10 | 45 → 8 | 0 | .2556 → .1875 | .3667 → .3125 | .4667 → .1250 | — |

The near-length direct-minus-CWR and direct-minus-words differences were respectively +.2500 and +.2500 on Chaudhuri, +.1311 and +.2131 on on006648, and +.1250 and +.1875 on Porter–Machery. A 10,000-draw paired poem bootstrap (seed 20261217) resampled poems and multiplied their multiplicities on each eligible pair. Both supported panels had 10,000 valid draws. The 95% percentile intervals conditional on the saved reader means were:

| Panel | Direct − CWR | Direct − words |
| --- | ---: | ---: |
| Chaudhuri | [.0244, .4531] | [.0116, .5000] |
| on006648 | [−.0600, .2833] | [−.0185, .3841] |
| Porter–Machery | Insufficient support | Insufficient support |

Porter–Machery had eight strict near-length pairs, below the minimum of 20 pairs with at least eight contributing poems. In on006648, word count tied on 47 of 61 near-length pairs and CWR tied on all 61; the word-count estimate comes from a small remaining set of unequal lengths. In Chaudhuri, the full-panel lexical controls (DSI and lexical diversity) were reproduced but were outside the near-length comparison; there is no corresponding near-length estimate for those controls. This is a restriction on observed length, not a causal control for length, genre, poem type, or other content differences. The panels have different constructs and units of sampling, so estimates are not pooled. Poem pairs share poems and reader means; intervals do not model reader uncertainty. Previously used panels and frozen predictions provide a sensitivity check, not independent confirmation, model calibration, or grounds for a scoring change.

[Public aggregate](aggregate.json) · [Projection checker](project.py). The aggregate contains no individual scores, poem texts, predictions or reader IDs. Verify the public projection with `python project.py --source <retained-aggregate-v1.json> --check`; the retained aggregate was independently regenerated from pinned local inputs. The projection checker does not read those private inputs or rerun grading.
