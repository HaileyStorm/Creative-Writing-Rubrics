# Dryad: matched development comparisons and sensitivity

This retrospective supplement compares previously saved model outputs against existing pooled reader ratings on the same selected stories. It adds no model requests or new human labels. It does not meet the original study's confirmation requirements or promote a rubric candidate.

For 12 of 30 selected development stories, saved results exist for historical Sol, an Oregon comparator and a Grok state reconstruction. Eighteen other Grok reconstructions remain provisional and are excluded. On those same 12 stories:

| Spearman correlation with pooled reader means | Grok reconstruction | Historical Sol | Oregon |
| --- | ---: | ---: | ---: |
| Well written | 0.508 | 0.455 | 0.480 |
| Enjoyed | 0.641 | 0.497 | 0.464 |

Across the 66 within-subset story pairs, direction credit gives half credit when either ordering ties. The respective credits are 0.674 / 0.644 / 0.667 for well written and 0.735 / 0.674 / 0.659 for enjoyed. These are comparisons of pooled means, not direct reader pairwise votes; the pairs share stories.

A later HBQ profile is available for only 10 of those 12 stories. The following is therefore a **different subset**, with all four methods evaluated on the same 10 stories:

| Spearman correlation with pooled reader means | Grok reconstruction | Historical Sol | Oregon | Later HBQ |
| --- | ---: | ---: | ---: | ---: |
| Well written | 0.389 | 0.322 | 0.225 | -0.188 |
| Enjoyed | 0.648 | 0.430 | 0.302 | 0.042 |

For the 12-story comparison, omitting one story at a time changes the Grok-minus-Sol correlation difference from -0.182 to 0.182 for well written and -0.055 to 0.200 for enjoyed. Each difference is negative in one omission and positive in the other eleven. These are descriptive sensitivity ranges, not confidence intervals or significance tests.

The samples were selected after historical outcomes and are small. Readers, stories and story pairs are dependent, and the model collections used different historical conditions. Grok scores here are reconstructed from saved verdict states with synthetic confidence, evidence and notes; they do not independently authenticate the original provider, model or context. The other methods use separate saved profiles. These results do not establish superiority, causality, generalization, independent confirmation or a human ceiling. The earlier DEV30 Sol-only analysis used a different cohort and keeps its own limitations and dispositions.

## Reproduction and boundaries

`summary.json` contains only aggregate counts, correlations, pair credits and leave-one-out ranges. `project.py` regenerates it from two exact retained aggregate files, verifies their hashes and checks shared correlation values. It does not reconstruct scores, inspect stories or ratings, or authenticate historical execution. The retained aggregates are not distributed here, so exact regeneration requires access to them:

```text
python -I -B project.py --matched <dryad-oregon-match-v1.json> --sensitivity <dryad-leave-one-out-v1.json> --output <new-summary.json>
```

The public summary contains no story text, story identifiers, individual ratings, model responses, credentials or account details. The source aggregate hashes are recorded in `summary.json`. For the earlier full-30 Sol-only development result and its reference-data caveats, see [that report](../hbq-dryad-sol-dev30-development-20261023/README.md); for the saved-state census limits, see [Census F](../hbq-census-native-f-v1/README.md).
## Frozen ladder projection on the full Sol DEV30

A separate state-only replay applied the frozen ladder alternative to all 30 saved Sol development verdict banks on a pinned current scoring runtime. The baseline reproduced every saved score and coverage value, and all 30 baseline and projected reports were scored. The projection changed **zero verdict states and zero scores**; its correlations and pair credits therefore equal the baseline values on this cohort. This is a negative activation result, not evidence that the alternative improves alignment.

A separate direct tally found four threshold criteria in one compiled module. Their ordered saved vectors were YES/NO/NO/NO in 25 stories, NO/NO/NO/NO in three, YES/YES/YES/NO in one, and YES/YES/NO/NO in one. None contains the lower-threshold conflict that the projection changes.

The replay supplied synthetic artifact and bundle identities, confidence, notes and minimum typed-evidence placeholders to satisfy the current bridge's structural admission. Those placeholders are **not** historical evidence or proof of native admission. The frozen projection was evaluated on a separately identified current runtime, not an authenticated historical executable. These selected, previously exposed development data cannot establish independent confirmation, a human ceiling or candidate promotion.

`ladder-summary.json` contains the aggregate projection; `project_ladder.py` regenerates it from the retained aggregate, which is not distributed here:

```text
python -I -B project_ladder.py --input <dryad-sol-ladder-current-v1.json> --output <new-ladder-summary.json>
```

The projection reproduces an aggregate, not the original verdict banks, direct vector tally or historical execution.
## Historical Grok-labeled state census

A separate scan used the retained native-F census for 100 historical Grok-labeled pass banks, with 178 stored criterion states per bank. It found four threshold states per bank and no case where a higher threshold was YES after a lower NO or unavailable state. The frozen ladder projection therefore has no state to change in this census.

| Ordered threshold states | Saved banks |
| --- | ---: |
| YES / NO / NO / NO | 78 |
| NO / NO / NO / NO | 11 |
| CANNOT_ASSESS / CANNOT_ASSESS / CANNOT_ASSESS / CANNOT_ASSESS | 9 |
| YES / YES / NO / NO | 1 |
| YES / YES / YES / YES | 1 |

The nine unavailable banks remain unavailable; they are not new failures or votes. The scan binds saved state banks to the prior parity inventory and the threshold definitions to the historical rubric comparison. It is not a new scorer replay or provider authentication. The 100-pass census overlaps earlier Dryad analyses and must not be counted as an independent cohort. Its historical retained, adopted and uncertain dispositions remain unchanged.

`reachability-summary.json` projects the anonymous census aggregate. With the retained aggregate, reproduce it using:

```text
python -I -B project_reachability.py --input <dryad-grok100-ladder-reachability-v1.json> --output <new-reachability-summary.json>
```

This projection is not a raw-verdict or native-execution replay.
## Post-hoc holistic-domain weight sensitivity

On the same previously selected 30 Sol development stories, a separate sensitivity sets the eight-point holistic domain's weight to zero and proportionally rescales the remaining domain weights to 100. Saved verdict states and penalty caps remain fixed. This is a whole-domain weight redistribution, not a single-criterion ablation, a changed judge response, or a way to remove questions from collection.

All 30 baseline and alternative scores remained scored. Baseline scores and coverage reproduced the saved values. Alternative scores were 1.3082 to 4.6216 points higher, averaging +2.6315; two of the 435 story pairs reversed strict score order.

| Reader axis | Baseline Spearman | Zero-weight Spearman | Baseline pair credit | Zero-weight pair credit |
| --- | ---: | ---: | ---: | ---: |
| Well written | 0.3419 | 0.3551 | 0.6126 | 0.6172 |
| Enjoyed | 0.3773 | 0.3870 | 0.6322 | 0.6368 |

Pair credit compares scores with pooled reader means, with half credit for ties. These 435 pairs share stories and readers. Domain selection followed observed threshold compression, and the 30-story cohort was selected after historical results. Small increases in these descriptive values do not establish improved human alignment, significance, causality, an expert judgment, a human ceiling or grounds for promotion. The replay uses saved states with synthetic confidence, evidence and notes on the pinned current scorer; it does not authenticate the historical execution.

`holistic-zero-summary.json` is an anonymous projection of the retained aggregate. Given that aggregate, reproduce it with:

```text
python -I -B project_holistic_zero.py --input <dryad-holistic-zero-v1.json> --output <new-holistic-summary.json>
```

This reproduces an aggregate, not the original bank replay or human data.

## Within-reader ordering on the selected development stories

The pooled-mean comparisons above can mix readers who rated different stories. A separate descriptive analysis compares a reader's two scalar ratings only when the same source evaluator ID rated both stories. These are derived orderings, not direct pairwise-preference votes, and story pairs may cross prompts or conditions.

Among 435 possible pairs in the previously selected 30-story Sol development set, 75 share at least one source evaluator ID. Sixty-nine IDs supply 87 reader-specific comparisons. Excluding reader ties, the saved Sol ordering agrees on 38 of 70 comparisons for **well written** and 38 of 75 for **enjoyed**. Averaging credit equally across the 56 and 59 IDs with strict comparisons gives 0.552 and 0.523, respectively. A tied model ordering would receive half credit; there were none in these strict comparisons.

The earlier matched 12-story subset is part of the same 30, not an independent panel. Ten of its 66 story pairs share a reader, giving 11 reader-specific comparisons. On strict comparisons, both Sol and the Grok state reconstruction receive 7/8 agreement for well written and 5/11 for enjoyed. Equal aggregate credits do not imply identical individual errors.

These are post-hoc selected development data. Stories and readers recur; evaluator IDs are source identifiers rather than independently authenticated people. The observations do not establish a human ceiling, population reliability, direct preference, causal effect, superiority or prospective validation. The original model/provider/context limitations and the Grok reconstruction caveat still apply. No new grading or human labels were collected.

`same-reader-summary.json` contains the anonymous aggregate. To reproduce this projection from the retained aggregate, which is not distributed here:

```text
python -I -B project_same_reader.py --input <dryad-reader30-v1.json> --output <new-same-reader-summary.json>
```

The projection checks source and arithmetic; it does not reopen original ratings or independently authenticate the historical collection.
