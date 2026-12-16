# Shared-Character clarity: natural-story follow-up

The seven-criterion confidence tie-break **did not meet** the frozen improvement screen. On the same 32 source-labeled human-written stories, its half-tie agreement with the reader-mean clarity order was **0.4509**, versus **0.4893** for direct clarity and **0.4530** for direct followed by longer text. The candidate fell 0.0385 below direct and 0.0021 below the length tie-break; the protocol required at least +0.03 over each. This is a negative within-source development result, not an independent confirmation or a reason to promote the candidate.

The selection excluded all 12 stories from the earlier [development comparison](../shared-character-clarity-development-v1/README.md). The tie-break was chosen after the earlier result. A fixed salted ID ordering selected these 32 before their rating values were interpreted; the complete reference CSV had already been decoded in memory. Both arms used the same text. Current-account Sol/high with tools disabled was requested; 64 saved first-attempt receipts were replayed and predictions frozen before analysis. Receipt replay binds recorded local evidence, not backend identity or physical transmission count.

All 32 planned cases have both predictions and a valid reader mean. Of 496 unordered pairs, 28 reader-mean ties are excluded, leaving **468** common strict-reference pairs. An agreement earns one, a predicted tie half and a reversal zero.

| Method | Agree | Tie | Oppose | Credit |
| --- | ---: | ---: | ---: | ---: |
| Direct clarity | 80 | 298 | 90 | 0.4893 |
| Direct, then seven-criterion confidence | 195 | 32 | 241 | 0.4509 |
| Direct, then longer text | 208 | 8 | 252 | 0.4530 |
| Seven-criterion confidence | 192 | 33 | 243 | 0.4455 |
| Longer text | 219 | 10 | 239 | 0.4786 |

The seven-criterion tie-break resolved 266 of the 298 direct ties and left 32 tied. More discrimination did not improve agreement on this panel. The direct and seven-criterion prompts measure related but different constructs; model confidence is not an established probability. These are shared stories and potentially shared readers, not 468 independent observations. Source labels and the exact reader presentation have not been independently authenticated; the earlier file exposure and same-source selection limit interpretation. No new human labels were collected.

[Prespecified protocol](PROTOCOL.md) · [Aggregate counts and input commitments](aggregate.json) · [Arithmetic checker](check_aggregate.py). Run `python check_aggregate.py` in this directory to verify the displayed partitions, credits and frozen screen. It checks the public aggregate, not the private records, native receipts or source-to-rating join; private stories and individual judgments are not published.
