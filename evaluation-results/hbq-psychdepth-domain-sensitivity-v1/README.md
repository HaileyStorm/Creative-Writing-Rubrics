# PsychDepth development sensitivity to domain omission

This retrospective calculation reuses 51 previously evaluated stories, five
repeated readers, and ten premises. It replays each saved verdict bank through
the pinned current scorer, removes one scoring domain at a time, and
proportionally redistributes its nominal points among the remaining domains.
All saved verdicts and penalty rules stay fixed. This is a sensitivity of the
scoring formula, not a rejudgment or a proposed new weight profile.

Across 110 within-premise pairs and 550 pair-reader slots, the original
equal-premise half-tie credit was 0.5457. All 51 scores remained available in
every alternative. The table reports strict pair-order reversals relative to
the original and the alternative's equal-premise credit.

| Omitted domain | Original points | Reversed pairs | Reader credit |
| --- | ---: | ---: | ---: |
| Task | 8 | 3 | 0.5463 |
| Character | 15 | 6 | 0.5350 |
| Movement | 19 | 6 | 0.5430 |
| Language | 16 | 5 | 0.5597 |
| Setting | 9 | 4 | 0.5337 |
| Effect | 10 | 5 | 0.5223 |
| Freshness | 10 | 0 | 0.5457 |
| Mechanics | 5 | 12 | 0.5797 |
| Holistic | 8 | 0 | 0.5457 |

No pair ties were created or resolved in these replays. The mechanics and
holistic rows reproduce earlier separately saved analyses. Zero within-premise
reversals do not imply no effect on absolute scores or cross-premise ranks.
Scores and the reference are different constructs, and readers, stories and
pairs are reused. Prior results and input-encoding findings were already known
before this analysis, so the table is post hoc: it cannot establish causality,
choose weights, support population superiority, or validate or promote a rubric.
The 51-case subset excludes other planned stories and is not the separate
53-case primary comparison.

`aggregate.json` contains the complete aggregate and source commitments.
`recount.py --visual-root <retained-root> --repo-root <pinned-scorer-checkout>
--output <new-file>` reproduces it when the already-retained private records,
reader references, and pinned historical source are available. Those inputs
are not distributed here. The script replays saved scorer inputs; it does not
prove original provider execution or independently validate human ratings.
