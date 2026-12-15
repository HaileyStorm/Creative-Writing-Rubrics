# PsychDepth: how much do comparator ties matter?

On this exposed development panel, the adapted PDS comparator frequently assigns the same dimension score to both stories. Its agreement on the smaller set where it distinguishes the stories can be considerably higher than its score over all strict reader comparisons. This does **not** establish that abstaining improves the comparator, or that the effect domain should replace CWR's overall score.

This is a post-hoc analysis of the same [51-story PsychDepth panel](../hbq-psychdepth-author-pds-20261214/) and [domain comparisons](../hbq-psychdepth-domain-dimensions-20261215/): ten premises, five recurring undergraduate readers, 110 within-premise pairs out of 158 planned, and 550 reader–pair slots per dimension. A strict reader slot means that one reader gave the two stories different scalar ratings. Each method receives one for matching that direction, zero for the opposite, and half for its own tie. These are derived comparisons, not direct pairwise votes.

| Reader dimension | Strict reader slots | PDS untied story pairs / 110 | Common strict slots where PDS untied | CWR overall: all strict | PDS: all strict | CWR overall: common | PDS: common | Effect domain: common |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Authenticity | 411 | 18 | 67 | 0.523 | 0.538 | 0.627 | 0.731 | 0.709 |
| Empathy | 422 | 30 | 119 | 0.514 | 0.586 | 0.622 | 0.807 | 0.685 |
| Engagement | 449 | 5 | 20 | 0.539 | 0.511 | 0.750 | 0.750 | 0.600 |
| Emotion provoked | 427 | 28 | 107 | 0.513 | 0.548 | 0.561 | 0.692 | 0.659 |
| Narrative complexity | 429 | 55 | 219 | 0.520 | 0.608 | 0.543 | 0.712 | 0.607 |

For example, PDS distinguishes only five of the 110 engagement pairs. Those pairs contribute 20 strict reader slots; both PDS and CWR overall agree with 15 of those 20. This is a selected subset, not 20 independent cases. On all 449 strict engagement slots, PDS ties 429 and therefore receives half-credit on each of them. The full partitions, including effect-domain and human ties, are in [aggregate.json](aggregate.json).

The "all strict" and "common" columns use pooled reader–pair slots, unlike the equal-premise values in the earlier reports. The common subset is defined by PDS's own non-ties and changes by dimension; it is not an unbiased matched sample of all pairs. The same readers and stories recur, and the dimensions and effect domain were inspected before this analysis. PDS and CWR differ in scale, prompt and construct; the effect score also reuses full-rubric judgments without overall penalties. Missing stories, historical presentation and possible encoding differences remain unresolved. These findings do not establish causation, population accuracy, independent confirmation, or a release decision.

To reproduce using the retained private inputs, run `python -B analyze.py --visual-root <retained-visualization-root> --output <new-output.json>`. The script checks source hashes, verifies that its original equal-premise CWR and PDS credits match the prior aggregate, and decodes only the already-exposed 51 selected stories' reader rows after byte-level filtering. It emits aggregate counts only; no individual story, score, judgment or reader rating is published.
