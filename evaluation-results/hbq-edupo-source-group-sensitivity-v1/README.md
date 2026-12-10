# EduPo comparator source-group sensitivity

On the exact released `all5.tsv` at Git blob `a196f9124590f9dbf144ed86746045b80713b22a`, the 100 poems comprise five source groups of 20. This post-hoc analysis compares the retained `ChatGPT-Semantics` score and a known-word proxy (`1 - Rules-Unknown-words`) with `Human-Overall-Imp`. The paper describes the model evaluator as GPT-4o-mini and overall impression as a single expert's assessment. This is historical comparator evidence, not a CWR run.

| Pearson correlation with expert overall impression | Combined 100 | Within-source centered |
| --- | ---: | ---: |
| Retained ChatGPT semantics | 0.5861 | 0.3359 |
| Known-word proxy | 0.5436 | 0.1911 |

The combined values round to 0.59 and 0.54, consistent with the [paper's Table 2](https://aclanthology.org/2025.eval4nlp-1.9/). Centering subtracts each source group's mean separately from its model and human scores; it is a descriptive within-group association, not proof of causal confounding or a confidence interval. The individual 20-poem group correlations for semantics range from -0.1420 to 0.4908; for the known-word proxy they range from -0.0190 to 0.5035. Group means and outcome selection, shared generators/prompts, ties and one overall assessor limit interpretation. The paper itself separately warns about human-written versus generated poems and model self-favoring.

Among the 950 possible within-group poem pairs, 267 have equal human overall scores, leaving 683 strict-reference pairs. Giving model ties half credit, ChatGPT semantics has 281 agreements, 109 reversals and 293 model ties (0.6259 credit); the known-word proxy has 347 agreements, 222 reversals and 114 model ties (0.5915). The same strict-reference pairs underlie both. Pairs share poems and a single reference assessor, so they are not 683 independent judgments; tie credit is a stated descriptive convention, not human accuracy.

Source `analyze_source_groups_v2.py` SHA-256 `db110b888420eaa6215edb394a6df20fbf53eba24c446cd6300379d3411e29ca`; aggregate `source-group-analysis-v2.json` SHA-256 `eba309b2c1801cfc9d3c877a0a42567baf0c0d24fe6e3096568ec686201b8a42`. Independent `verify_group_results.py` SHA-256 `ef20adee8eb9554e172b4d04efdc0f990d72268a7f7baad4d16bc787f921572e` used Decimal arithmetic and independently enumerated pairs, reproducing both overall/source-centered correlations and pair counts. Actual public rating values were decoded in local memory, but no individual values, identities or poem text were emitted. The initial local v1 computed the raw unknown-word rate with its original lower-is-better orientation; v2 explicitly converts it to a higher-is-better known-word proxy. Both local outputs remain retained.

This is a comparison on previously published, exposed development data with no new evaluator call and no native CWR scores. It does not establish independent confirmation, CWR alignment, causality, statistical superiority or promotion. Source-specific text rights, exact historical reader presentation and the prior-exposure boundary remain unresolved; do not publish the poem texts or individual ratings.

To reproduce with the separately obtained pinned table, run `python analyze_source_groups_v2.py PATH_TO_ALL5_TSV NEW_OUTPUT.json`, then `python verify_group_results.py PATH_TO_ALL5_TSV NEW_OUTPUT.json`. The source table is not included here; the analyzer checks its Git blob ID before use. The independent recount checks arithmetic but does not authenticate its input by itself.
