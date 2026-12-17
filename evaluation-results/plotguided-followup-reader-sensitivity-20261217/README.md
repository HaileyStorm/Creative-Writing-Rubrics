# Plot-guided second 40: same-reader sensitivity

On the same 40 stories, both CWR tie-breaks improved the direct plausibility judge’s ordering agreement with individual readers who rated both stories. With equal weight per reader, the local-sequence tie-break gained **+0.0222** and the full seven-leaf confidence projection **+0.0277**. This was a retrospective comparison. The original prespecified local-sequence screen remains failed.

The primary sensitivity uses **1,889 strict and 756 tied reader–pair slots** across 651 distinct story pairs with a strict slot. Each slot is one reader rating both stories in a pair. Of 19 readers who supplied the 200 selected ratings, 12 co-rated at least one pair and **10** supplied a strict slot. Agreement earns 1, a method tie earns ½, and reversal earns 0; reference ties are excluded. Equal-reader weighting averages per-reader credit; pooled-slot weighting gives every strict slot the same weight.

| Peer set and weighting | Strict / tied reference slots | Direct | Then local | Then full | Peer mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Other four ratings per story, equal reader | 1,889 / 756 | 0.8974 | 0.9196 | 0.9251 | 0.9352 |
| Other four ratings per story, pooled slot | 1,889 / 756 | 0.8838 | 0.9037 | 0.9066 | 0.9018 |
| Same other readers for both stories, equal reader | 1,881 / 754 | 0.8974 | 0.9196 | 0.9252 | 0.9167 |
| Same other readers for both stories, pooled slot | 1,881 / 754 | 0.8838 | 0.9038 | 0.9067 | 0.8751 |

The peer comparison ranks stories by their other readers’ mean ratings, excluding the focal reader. The other four readers per story can differ. The common-peer estimate uses only readers who rated both stories after excluding the focal reader; it drops 10 co-rated slots and can rely on just one other reader. Both tie-breaks trail the other-four peer estimate with equal-reader weighting and exceed it with pooled-slot weighting. Both exceed the common-peer estimate under either weighting. These comparisons depend on peer matching and weighting; the peer mean is neither a human ceiling nor evidence that a model is superior to humans.

Both rules preserve strict direct judgments. Among 293 direct ties on strict reference slots, local yields 168 / 32 / 93 and full yields 187 / 5 / 101 (agree / tie / oppose). The added correct orders therefore come with added reversals.

The [original reader-mean study](https://github.com/HaileyStorm/Creative-Writing-Rubrics/tree/622ecb90c0e94ecfbabe8bc0e26d781089a20666/evaluation-results/hbq-plotguided-local-followup-20261216) used 674 strict story pairs (106 reference ties excluded). The local tie-break scored 0.8702 versus 0.8657 direct, a gain of +0.0045, below its required +0.03 even though it exceeded the length tie-break control. That screen used reader means, a different comparison unit. The full tie-break was a comparator, not the preselected candidate.

The sensitivity reuses the already-opened second 40-story panel, the same frozen model judgments, and the same selected human answers. Stories, focal readers, peer ratings and repeated pair slots are dependent. These are descriptive estimates, with no population interval, calibrated-probability claim, independent confirmation or basis to promote a rubric.

[Aggregate](aggregate.json) · [Reproducer](reproduce.py). The package has no individual reader IDs, scores, stories or predictions. With the retained aggregate and report, run `python reproduce.py --source <aggregate-v1.json> --record <REPORT.md> --check` to verify the published projection byte for byte. This does not recount the private raw ratings.
