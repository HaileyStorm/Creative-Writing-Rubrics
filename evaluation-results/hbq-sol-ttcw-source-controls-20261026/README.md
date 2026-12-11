# TTCW source controls on the completed initial snapshot

A post-result development sensitivity check asks whether simple source features associate with the already-opened expert mean on the same available works. Controls, input commitments and exact memberships were frozen before this analysis read targets or source text. report.json contains public-safe aggregate results; private-features.json and the freeze/preflight files remain private.

## Observed fixed-cohort associations

| Works /plots | Cached HBQ/expert rho | Control | Control/expert rho | HBQ minus control | HBQ/control rho |
|---|---:|---|---:|---:|---:|
| 28 /12 | 0.711917 | constant_zero | undefined | undefined | undefined |
| 28 /12 | 0.711917 | lexical_token_count | -0.594544 | 1.306461 | -0.631089 |
| 28 /12 | 0.711917 | raw_type_token_ratio | 0.780750 | -0.068833 | 0.512863 |
| 29 /12 | 0.686260 | constant_zero | undefined | undefined | undefined |
| 29 /12 | 0.686260 | lexical_token_count | -0.585259 | 1.271519 | -0.546798 |
| 29 /12 | 0.686260 | raw_type_token_ratio | 0.783309 | -0.097049 | 0.483744 |

The predetermined raw TTR control has a numerically higher expert association than cached HBQ in both available cohorts. This strengthens the objection that the observed HBQ association alone cannot establish a distinctive quality signal. It does not identify a causal explanation or establish control/method superiority; TTR is itself length-dependent, and the cohorts are selected and clustered. No direction was reversed to favor a control.

## Denominators and scope
The primary cohort is the exact all-five shared28; the secondary is the distinct exact HBQ numeric29. Both represent12 plots out of the planned36 works. HBQ expert correlations are copied from saved401 (0.7119170412541377 and0.6862598695958416), never recomputed. Other methods reuse exact-membership cached points when available; only newly needed same-cohort points are calculated. TTCW14 lacks one score on the fixed29 cohort and remains unavailable there, rather than silently switching to28. A constant-zero or constant native-score rank correlation is undefined, not zero.

Predetermined controls are constant0, Unicode lexical token count, and raw casefolded type/token ratio. Tokenization uses `[^\W_]+(?:['’][^\W_]+)*`: digits count, and underscores/hyphens separate tokens. Types use casefold only, without stemming, Unicode normalization, stopword removal or fitted weights. This count is not a linguistic word count. Raw type/token ratio inherently depends on length. Directions remain raw; no transformation or post-target selection occurs.

Each control/expert association and HBQ/control association is newly calculated. HBQ-minus-control is a point difference on exactly the same works. This is a cheap objection check, not residualized or causal modeling: both strong and weak feature associations admit several explanations, including plot/condition dependence and actual aspects of writing. It cannot distinguish quality from verbosity or establish a method winner, improvement or human-alignment gain.

The original33-shared-work rule is unmet; availability selection and within12-plot dependence remain. No bootstrap or new confidence interval is estimated. Universal full36 missing-outcome bounds[-1,1] for correlations and[-2,2] for differences are not confidence intervals or tight identified bounds. Existing expert means are42 binary ballots per story, not42 independent experts or direct preference votes. No unused confirmation or new labels are opened.

See the [initial development report](../hbq-sol-ttcw-initial-development-20261026/README.md) for separate saved comparisons. This analysis performs no provider, native, scorer or live-journal operations. Public candidates report.json and this README contain no source text, quotations, individual targets, story/native identities or local paths. The private join is retained separately. Source generation had a pre-execution syntax failure recorded in freeze.json; the authorized actual analysis is attempted once.

## Additional saved readability controls (development)

The same 28- and 29-work cohorts were matched by exact UTF-8 source-text hash to 29 unique records in the authors' [processed TTCW texts](https://github.com/grmarco/the-reader-is-the-metric/blob/0dffad637c18724f562f09760d8acd928f247a9d/datasets/0_texts/ttcw_short_stories.json) and to their [saved metrics](https://github.com/grmarco/the-reader-is-the-metric/blob/0dffad637c18724f562f09760d8acd928f247a9d/datasets/1_metrics/ttcw_short_stories_metrics.json) by story ID and index. We selected Flesch reading ease and mean sentence length before inspecting their associations, following the separate synopsis-input preparation; raw feature direction is retained.

| Cohort | Cached HBQ vs. expert | Flesch vs. expert | Sentence length vs. expert |
|---|---:|---:|---:|
| All-five 28, 12 plots | 0.711917 | 0.101893 | 0.239134 |
| HBQ numeric 29, 12 plots | 0.686260 | 0.107695 | 0.226448 |

Values are Spearman rank correlations with the existing expert means. The HBQ associations reproduce the previously saved numbers; an independent rank calculation reproduced all six correlations. These two controls show weaker associations in this selected dataset than the previously reported raw TTR control, which remains numerically stronger than HBQ. Different features probe different constructs; reading ease has no predetermined desirable direction. These results do not demonstrate quality, a causal effect, statistically reliable differences, method superiority, human validation or independent confirmation. The two cohorts overlap, are selected from the same 12 plots, and are not independent replications. The author-computed metrics were not independently rerun; the inspected source implementations are not an attestation of the saved runtime.

[readability-controls.json](readability-controls.json) contains aggregate results only. `reproduce-readability.py --texts <file> --metrics <file> --features <private-features.json>` checks exact source hashes and writes the aggregate JSON to stdout. The text and metric inputs are public upstream; the existing original cohort feature and expert file is retained privately and is not redistributed. No new judgments, grading calls, scores, or human labels were produced.

## Within-plot comparisons

As a post-result sensitivity check, we compared only works sharing the same plot, using the existing fixed expert means and the previously specified higher-is-higher TTR control. Each prediction earns one credit for matching the expert-mean ordering, zero for the reverse, and half for a tie on either side.

| Cohort | Pair-bearing plots | Pairs | HBQ pooled credit | TTR pooled credit | HBQ equal-plot credit | TTR equal-plot credit |
|---|---:|---:|---:|---:|---:|---:|
| All-five 28 | 10 of 12 | 22 | 20/22 (0.9091) | 20/22 (0.9091) | 0.9333 | 0.8667 |
| HBQ numeric 29 | 11 of 12 | 23 | 21/23 (0.9130) | 21/23 (0.9130) | 0.9394 | 0.8788 |

For the 28-work cohort the methods choose the same direction on 18 pairs and opposite directions on four; neither predicted ties and the derived expert means did not tie. Their identical pooled totals therefore mask different errors. Equal-plot weighting differs because plots contribute different numbers of available pairs. The two cohorts overlap and these are dependent, availability-selected stories and shared assessors; expert directions come from criteria-based means, not direct reader preferences. This is not a causal adjustment, independent replication, confidence interval, superiority claim or evidence for promotion. The original shared-33-work threshold is unmet.

[within-plot-controls.json](within-plot-controls.json) contains aggregate output. `reproduce-within-plot.py --features <private-features.json>` checks the retained private source hash and emits the result; neither texts nor individual targets are published.
