# Reader agreement on a short-fiction development panel

On available comparisons, an adapted single-model psychological-depth judge agreed with readers slightly more often than CWR. The difference is **not conclusive**: missing model results permit a full-panel difference in either direction.

The selected development panel contains 61 model-written stories from ten premises in the [PsychDepth dataset](https://github.com/PlusLabNLP/psychdepth/tree/dcdbb4fa2ae63fc347cd0164c9603dd2461380fa). Five selected undergraduate readers rated the stories on five dimensions. These are informed nonexpert readers, not an independent professional expert panel. CWR and the comparator used Sol/high on the current account; the single-response comparator is an adaptation, not a reproduction of the original multi-persona evaluator. The saved local checks do not authenticate the provider backend or physical transmission count.

For each pair of stories sharing a premise, we compare each method's ordering with each reader's average of the five ratings. Agreement receives 1, disagreement 0, and a tie on either side 0.5. We average PDS-minus-CWR within each premise and then weight premises equally.

| Primary quantity | Result |
| --- | ---: |
| Planned pair-reader slots | 790 |
| Slots available for both methods and reader | 600 |
| Available comparison: adapted PDS minus CWR | +0.0556 |
| Full-panel missing-outcome completion bounds | −0.1746 to +0.2997 |


Those bounds assign unknown credits their possible extremes under the fixed planned weights. They are not confidence intervals. The available comparison is conditional on which results exist; the full-panel point is unavailable. The same readers and premises recur, so pair-reader slots are not independent observations. Previously exposed premise groups were excluded, but an unmapped public example and prior semantic overlap remain unresolved. This is development evidence, not unused confirmation.

A separate post-hoc bootstrap resamples the ten observed premises while keeping the same five readers and available pairs fixed. Its exact 2.5th–97.5th percentile range for the available comparison is **−0.0727 to +0.1739**. The selected premises are not a random sample; treating them as exchangeable is an assumption. This conditional range is not a population confidence guarantee and does not account for missing predictions or uncertainty in the reader panel.

## Post-hoc simple controls

On the 51 stories scored under the same current runtime, the exploratory equal-premise reader-agreement credits were 0.546 for CWR, 0.603 for the PDS adaptation, and 0.594 for casefolded word count. The corresponding pooled Spearman correlations with the five-reader mean were 0.081, 0.502, and 0.500. These are not the original 53-story matched comparison: the controls use 110 same-premise pairs and 550 dependent reader slots. They were chosen after outcomes were visible; source-encoding uncertainty may affect tokenization. Similar association with length does not prove that length caused a preference or that the methods always agree.

A further post-hoc sensitivity resamples both the ten premises and the five readers on this **51-story** subset, using the same reader resample across all selected premises and preserving the story pairs within each premise. With 20,000 seeded paired resamples, the PDS-minus-CWR equal-premise point difference is +0.0573 and the 2.5th–97.5th percentile range is **−0.0880 to +0.1847**. This differs from the 53-story premise-only analysis above. Both resampling dimensions assume the observed units are exchangeable; they do not address missing predictions, nonrandom selection, different method contexts, or uncertainty within a premise. The range is a conditional development sensitivity, not a population confidence guarantee or evidence of superiority.

A separate retrospective mechanics ablation removes its five points and proportionally redistributes them across the other domains while preserving saved judgments and penalties. On the same 51 stories, equal-premise reader credit changes from 0.5457 to 0.5797 (+0.0340); 12 of 110 within-premise orderings reverse. A paired crossed resampling of the ten prompts and five readers gives a conditional 2.5th–97.5th percentile range of **−0.0080 to +0.0813** (20,000 draws). The candidate was selected after these results were seen; the range depends on exchangeability of observed prompts and readers and does not address selection, missing outcomes, source encoding, or uncertainty within prompts. It is not prospective validation or a reason to change the rubric weights. Previously reported word-count and PDS point estimates on this subset are 0.5943 and 0.6030, respectively.

On these same matched pairs, the paired word-count-minus-ablation credit difference is +0.0147 with a conditional crossed-resampling range of **−0.0853 to +0.1147**; PDS-minus-ablation is +0.0233 with a range of **−0.1043 to +0.1420**. Both use the same 20,000 prompt-and-reader draws and limitations as above. These wide ranges do not establish either comparator or the ablation as superior; this remains a post-hoc development comparison.

The similar pooled correlations hide different predictions. Across those 110 same-premise pairs, PDS and word count point in the same direction for 59 pairs, opposite directions for 20, and at least one ties for 31. On the 20 disagreement pairs, pooled reader credit was 0.645 for PDS and 0.355 for word count, across 100 dependent reader slots. This subset was selected after observing predictions and is not the equal-premise primary analysis; it does not establish a causal explanation or general superiority.

## Score resolution

In the same 51-story current-runtime subset, CWR used 51 distinct scores on its 0–100 scale (range 29.5401–67.4997); the PDS adaptation used six distinct scores on its 1–5 scale (range 1.4–2.4), with 24 stories sharing its most frequent score. CWR tied on none of the 110 same-premise pairs; PDS tied on 31. Neither reached an exact scale endpoint. Four PDS scores and no CWR scores lay within the lowest 10% of their respective native ranges; none lay within the highest 10%.

On these same pairs, CWR and PDS ranked in the same direction 44 times and in opposite directions 35 times; the remaining 31 were PDS ties. On the opposite-direction pairs, pooled reader agreement credit was 0.354 for CWR and 0.646 for PDS across 175 dependent reader comparisons. On the tied PDS pairs, CWR received 0.461 and PDS received the tie credit of 0.5 across 155 comparisons. These post-hoc subsets are defined by the observed predictions and are not the equal-premise primary analysis.

Excluding all 31 PDS-tied pairs leaves 79 pairs. Excluding an additional 24 reader ties leaves 371 reader comparisons; CWR agrees on 212 (0.571) and the PDS adaptation on 263 (0.709). This pooled, post-hoc subset is selected by the comparator’s observed tie status, not the equal-premise primary; readers and premises recur. The contrast therefore does not establish general superiority or a causal effect of tie handling.

On this same non-tied subset, weighting each of the ten premises equally gives 0.570 for CWR and 0.658 for the PDS adaptation. The adaptation has higher agreement on six premises and CWR on four; premise-level differences range from −0.556 to +0.385. Leaving out one premise at a time leaves the equal-premise difference between +0.055 and +0.159. These are descriptive sensitivity checks, not confidence intervals: the subset is selected by the observed model predictions, its premise denominators range from 9 to 67 comparisons, and the same readers recur.

These are availability-selected development results, not evidence of accuracy or superiority. Different native scales and score construction affect resolution; more distinct scores alone do not establish better discrimination against reader judgments.

## Fixed common-criteria sensitivity

The strict report comparator treats different applicability patterns as incompatible. To explore a single common scale on these same 51 stories, we selected the 106 positive criteria assessed YES or NO on *every* story, renormalized their original within-domain weights and retained all nine domain point allocations, and computed one common-bank score per story. This retrospective bank changes the criterion set and excludes penalties and gates; it does not change or replace CWR's strict comparator.

The common-bank and canonical final-score directions agree on 102 of 110 same-premise pairs and reverse on eight. Their equal-premise reader credits are 0.5483 and 0.5457, respectively, compared with 0.6030 for the PDS adaptation on the same subset. The common bank was selected after observing which criteria were assessed in this panel; selection can omit relevant criteria and bias results. These dependent development comparisons do not establish that the common bank improves accuracy or is suitable for new stories.

## Evidence normalization sensitivity

In the 51 current-runtime stories, the saved normalizer converted 30 nonverbatim quote claims to summaries. In 12 stories, one converted quote was the sole evidence item for a verdict. A post-hoc hypothetical that marks those 12 verdicts unassessed changes eight of 1,275 all-story pair orderings and one of 110 same-premise pair orderings, using rounded point scores. Eleven scores rise and one falls, while coverage decreases in all 12 cases.

This is a sensitivity analysis, not a finding that those verdicts were wrong or unsupported: a nonverbatim quote can still convey valid evidence. It does not determine which ordering is better or establish a change in human alignment. The original results remain unchanged, and these 51 stories are not the full 53-story matched comparison.

Seven stories have incomplete held CWR attempts, and one additional story has CWR but no PDS result. Missing outcomes remain missing. This report does not establish a method's general superiority, human validation, provider settlement, or grounds to promote a rubric candidate.

## Reproduction

`summarize.py --primary <psychdepth-reader-aggregate-final-v1.json> --controls <lexical-controls-v1.json>` verifies the exact hashes of the two retained local aggregate records and extracts the numbers above. Those aggregates, story text, individual ratings and individual model responses remain local. Optional `--premise-bootstrap <premise-bootstrap-exact-v1.json>` extracts the conditional range from a hash-bound local aggregate. `exact_premise_bootstrap.py <premise-differences.json>` independently enumerates the bootstrap given a JSON array of ten exact rational strings, one per premise; those inputs remain local and the script does not reconstruct or authenticate the underlying joins. An optional `--direction <length-pds-direction-v1.json>` extracts the disagreement analysis from its hash-bound local aggregate. Optional `--common-bank <fixed51-common-bank-20261210.json>` extracts the common-criteria sensitivity. Optional `--ranking-disagreement <fixed51-ranking-disagreement-20261210.json>` extracts the post-hoc ranking breakdown. Optional `--scalar-diagnostics <fixed51-score-diagnostics-20261210.json>` extracts score resolution. Optional `--premise-nontie <psychdepth-nontie-premises-20261210.json>` extracts the premise-weighted sensitivity. Optional `--evidence-census`, `--quote-sensitivity`, and `--quote-order` arguments extract the normalization sensitivity from three hash-bound local aggregate records; supply all three together. `crossed_premise_reader_bootstrap.py <contrast-grid.json>` reproduces the crossed sensitivity from a local 10-by-5 grid of rational paired differences; the private grid is not published and the calculator does not reconstruct it from the original data. The script does not independently reconstruct the original source-to-rating joins or authenticate model calls. The upstream repository's MIT license and the rights of underlying third-party story material are separate matters; no source data are redistributed here.
