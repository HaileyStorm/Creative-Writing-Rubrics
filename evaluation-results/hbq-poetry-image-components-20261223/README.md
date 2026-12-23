# What does image interaction add to concrete detail?

On four previously opened poetry panels, adding the judge's confidence about image interaction to its confidence about sensory detail did not consistently improve agreement with reader ratings. The two criteria usually cite different wording. These observations support keeping the distinction for diagnosis while withholding a change to the scoring rule.

CWR asks whether a poem's central images can be apprehended concretely or through the senses, and separately whether images interact, transform or accumulate meaning. Readers rated vividness (Chaudhuri) or imagery (other panels). None of these endpoints isolates the literary effectiveness of an image. A weak relationship to those ratings is not evidence that interaction is irrelevant to craft.

## Matched ordering credit

Every method in a row uses the same poems. Reader-mean ties are excluded. Agreement earns 1, opposition 0 and a model tie ½. The canonical column is the six-question image/language score, not the full rubric. The confidence columns use the saved confidence for YES and one minus confidence for NO. The two imagery questions have equal weight; the six-question projection uses all assessed leaf weights. Unassessed answers are omitted, never counted as failures.

| Panel | Poems | Strict pairs | Canonical | Six confidence | Concrete | Interaction | Both imagery | Direct vividness | Words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Chaudhuri | 23/25 | 252 | .4702 | .5317 | .6448 | .6270 | .6488 | .7044 | .6825 |
| Porter–Machery | 10/10 | 45 | .2556 | .3111 | .4000 | .3222 | .3556 | .3667 | .4667 |
| on006648 sensory | 27/27 | 351 | .5342 | .6923 | .6197 | .6296 | .6766 | .6097 | .5399 |
| on006648 expansion | 28/28 | 377 | .5119 | .5915 | .6180 | .5438 | .6101 | .5650 | .5411 |

Two Chaudhuri poems lack an applicable concrete judgment, one also lacks an applicable interaction judgment. Requiring both makes this a stricter subset than the prior 24-poem analysis allowing either question. Chaudhuri and the expansion each exclude one tied reader pair. Both on006648 panels share the same reader pool.

| Panel | Both minus concrete, 95% interval | Both minus six confidence, 95% interval |
|---|---:|---:|
| Chaudhuri | +.0040 [−.0633, .0669] | +.1171 [.0188, .2346] |
| Porter–Machery | −.0444 [−.2683, .1250] | +.0444 [.0000, .1579] |
| on006648 sensory | +.0570 [−.0192, .1338] | −.0157 [−.1509, .1291] |
| on006648 expansion | −.0080 [−.1105, .0918] | +.0186 [−.0586, .1027] |

Chaudhuri gives the clearest example of information lost in aggregation. Dropping diction, figurative language, compression and cliché from the confidence projection improved the point estimate by .1171. Yet the two-question result still trailed direct vividness and word count, and its advantage over all six did not generalize consistently. Even on the 27 expansion poems with both questions answered YES, concrete alone scored .6143 versus .6057 for both, .5400 for interaction and .5000 for the canonical score.

## Evidence reuse when both judgments were YES

| Panel | Both YES | Both have exact quotes | At least one identical quote | Identical nonempty quote sets |
|---|---:|---:|---:|---:|
| Chaudhuri | 23 | 23 | 4 | 0 |
| Porter–Machery | 8 | 7 | 0 | 0 |
| on006648 sensory | 27 | 22 | 2 | 1 |
| on006648 expansion | 27 | 20 | 3 | 2 |

Equality is literal string equality within a poem, ignoring duplicate copies of the same quote. Different excerpts can refer to the same image, and one passage can support two valid judgments. A reference without an exact quote can still be valid. Neither reuse nor its absence proves evidential quality or independence.

## Reproduction and limits

The [analyzer](image_components.py) verifies the pinned private predictions and references, then the saved score and verdict bytes. It checks the six verdicts against scored questions before extracting confidences and quotation sets. It does not send requests or replay the native sessions. The [aggregate](image-components-v1.json) includes source hashes, coverage, pair partitions, uncertainty, and the both-YES sensitivity. No text, quote, participant identifier or individual score is included.

From a host with the original private study and live roots, Python and NumPy, choose a new output path:

```text
python -B image_components.py --live <live-root> --studies <private-study-root> --output <new-aggregate.json>
```

The paired percentile intervals resample poems within each panel 4,000 times (seed 20261223) and weight each pair by the product of its poems' multiplicities. No draw was undefined. Intervals condition on the original reader means and judge outputs. They do not account for reader resampling, model variability, selection or multiple comparisons. The analysis is exploratory, self-reported confidence is uncalibrated, and no panel provides fresh confirmation.
