# Playability comparison within and across story generators

The confidence projection's pooled gain over the canonical character-sheet score did not hold within generators. On the same 33 expert-rated tabletop backstories, confidence scored **0.243 versus canonical 0.336** on 107 strict pairs from the same generator. Across generators it scored **0.665 versus 0.568** on 391 pairs. Confidence was below canonical within all five generators, though one group had only one strict pair. Direct playability led on the pooled and same-generator comparisons.

| Matched pairs | Strict pairs | Expert ties excluded | Canonical | Confidence | Direct | Author LPI | Word count |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 498 | 30 | .518 | .574 | .721 | .597 | .457 |
| Same generator | 107 | 10 | .336 | .243 | .556 | .458 | .495 |
| Different generators | 391 | 20 | .568 | .665 | .766 | .636 | .446 |
| Same recorded design cell | 52 | 2 | .337 | .250 | .481 | .462 | .481 |
| Different cells | 446 | 28 | .539 | .612 | .749 | .613 | .454 |
| Same source gating arm | 250 | 12 | .496 | .556 | .708 | .604 | .474 |
| Different gating arms | 248 | 18 | .540 | .593 | .734 | .591 | .440 |

Each method receives one point for matching the expert mean's order, half a point for a prediction tie, and zero for the opposite order. For example, the same-generator canonical score had 16 correct, 40 tied, and 51 opposite predictions. Confidence had 26 correct, zero tied, and 81 opposite predictions. `aggregate.json` includes these partitions for every method and group, including the five generator groups with 34, 52, 1, 9, and 11 strict pairs. Three of the original 36 stories lacked enough expert ratings and are outside the matched comparison.

In a descriptive bootstrap of 5,000 draws that resamples stories within each observed generator, the confidence-minus-canonical difference was **−0.093** for same-generator pairs (95% percentile interval [−0.190, −0.005]) and **+0.097** for different-generator pairs ([+0.040, +0.156]). Both methods use the same resampled stories on each draw. These intervals hold the observed generator groups and expert means fixed. The same stories recur across pairs, experts may rate multiple stories, and the bootstrap cannot account for shared raters or changes to the panel of generators. The strata were chosen after the pooled results had been examined. This one-setting analysis does not establish a causal effect of generator, an independent confirmation, or a general ranking of writing evaluators. It argues against promoting this confidence projection on the pooled gain alone.

To reproduce, run `python analyze.py --study-root PATH --output new-aggregate.json` against the retained private Ludic study directory. The script checks exact archive, prediction, selected expert-mean projection, and original aggregate hashes; it independently reproduces every original pooled pair count before splitting the 33 matched stories. The only archive member used is the story and design-metadata member: it is decoded in memory, only IDs and design fields are retained, numeric source values are discarded, and the archived human-rating file is not opened. The analysis reuses already examined expert means and saved model outputs. Individual story text, scores, and rater data are not in the report or output.
