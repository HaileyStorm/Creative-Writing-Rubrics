# How predictable were the saved criterion states?

For each of 178 criteria and each of 51 previously scored PsychDepth development cases, a simple baseline predicts the most common recorded state for that criterion among the other 50 cases. It abstains if the most common training state is tied. The four states remain distinct.

| Result | Criterion-case positions |
| --- | ---: |
| Correctly predicts the saved state | 7,126 |
| Predicts a different saved state | 1,827 |
| Abstains on a training-mode tie | 125 |
| Total | 9,078 |

That is 78.50% correct across all positions, counting abstentions as not correct, or 79.59% among the 8,953 positions with a prediction. Always predicting YES would match 4,466 of 9,078 saved states. Thirty-three criteria had a constant saved state across these cases. YES and NO have different meanings for penalties and positive criteria, so these counts are not interchangeable quality scores.

This retrospective calculation predicts the model's **recorded labels**, not human truth or a fresh model judgment. The cases share premises and prior exposure; leave-one-case-out does not hold out those premises or establish generalization. It cannot establish judge accuracy, literary quality, repeatability under another run, or the benefit of changing the rubric. The calculation is an outcome-informed diagnostic, not a candidate for deployment. The related [saturation analysis](../hbq-psychdepth-reader-alignment-v1/criterion-saturation-public-v1.json) lists the constant criteria.

`portable_verdict_baseline_v1.py --coverage PRIVATE_COVERAGE.json` reproduces the aggregate from the retained criterion coverage index after checking its SHA-256. The private input is not distributed. A separate direct leave-one-out recount reproduced the four totals. Source hashes are consistency checks, not authentication of the historical model or provider.

## Holding out entire premises

A follow-up holds out all stories from each of the ten premises before taking the per-criterion mode across the remaining cases. It matches 7,094 of 9,078 saved states (78.14%), differs on 1,932 and abstains on 52 tied modes. Equal-premise accuracy is 78.27%; individual premise accuracies range from 75.94% to 83.01%. These are descriptive proportions with abstentions counted as not correct, not confidence intervals. Training counts weight stories equally, and shared readers and prior exposure remain. As above, these are predictions of existing model labels, not human correctness or new judgments.

The separate `portable_premise_heldout_v1.py --checkpoint-index CHECKPOINT.json --queue QUEUE.json --score-root SCORE_ROOT` regenerates the supplement from hash-bound private inputs. The score-root layout matches the related criterion-coverage join. A separate direct enumeration reproduced all three totals.
