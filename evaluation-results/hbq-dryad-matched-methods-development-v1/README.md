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