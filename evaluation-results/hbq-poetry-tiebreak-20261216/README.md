# Poetry imagery: post-hoc score tie-breaks

Two previously completed poetry studies evaluated the same six-question CWR image-domain score and a direct 1–7 vividness judgment against related reader references. This follow-up asks whether using one as a tie-break for the other improves their ordering. The rules were chosen after seeing the prior results and use no new judgments.

| Higher score ranks first | Chaudhuri: 25 poems, 299 strict pairs | Porter–Machery: 10 poems, 45 strict pairs |
| --- | ---: | ---: |
| CWR image score | .455 | .256 |
| Direct vividness | .742 | .367 |
| CWR, then direct on ties | .592 | .300 |
| Direct, then CWR on ties | .719 | .300 |
| Direct, then word count on ties | .749 | .378 |
| Word count | .711 | .467 |

Pair credit gives half a point to a method tie and excludes reader-mean ties. For Chaudhuri, CWR/direct/CWR-then-direct/direct-then-CWR/direct-then-words tie on 150/60/30/30/2 strict pairs; on Porter the respective counts are 7/7/1/1/0. The two hybrid CWR/direct priorities break many ties, yet both score below direct alone on both panels. Length as a direct-score tie-break improves these particular numbers slightly; it still trails length alone on Porter. These selected, exposed samples are small and the comparisons share poems and readers. Porter asks readers about imagery, not exactly the same construct as vividness; presentation and author-label contexts also differ. The results neither establish a general winner nor justify changing canonical CWR weights.

The source-bound `analyze.py` checks the retained prediction and reference hashes, joins exact case ordinals, computes all pair partitions and emits only aggregates. The first local attempt stopped at a mistyped Porter prediction hash before output; correcting it yielded the recorded result. Private poems and individual ratings remain local. A distinct, prospectively frozen sensory-specificity measure tested against suitable human references is still needed before a product scoring change.
