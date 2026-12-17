# Grounded player choice: a synthetic mechanism check

A stricter wording for the choice component of a tabletop backstory evaluator
distinguished **two of four** intended contrasts. The earlier wording tied all
four. The revised wording still gave the highest choice score to six of eight
texts, including both versions of the implicit-choice case. It **failed** the
predeclared exploratory screen and is not a validated replacement.

This follow-up was motivated by a [previous comparison](../hbq-ludic-table-entry-20261216/README.md)
in which the choice-and-hook candidate put 28 of 29 common backstories at its
maximum and trailed the direct judge and source index. Saturation did not itself
prove the individual assessments were wrong. The four new pairs are
assistant-written, not human-rated, and were designed after that result to
contrast specifically grounded stakes with vaguer consequences. The two texts
in each pair have equal word counts, but their content and phrasing differ.
The implicit-choice pair permits reasonable disagreement about whether the
contrast also supports meaningful distinct consequences.

The same eight texts received the original two-axis prompt and a revised prompt
on current-account Sol/high. Only the top choice-category wording changed: the
new wording asks for a distinct text-grounded consequence for each course,
permits a direct specific inference, and does not require explicit option
sentences. The unchanged hook axis was also collected, but the screen concerns
choice. Arm order was alternated; this is not a repeated-judge or randomized
population study.

| Choice outcome | Original | Revised |
| --- | ---: | ---: |
| Intended direction, of four pairs | 0 | 2 |
| Ties | 4 | 2 |
| Opposite direction | 0 | 0 |
| Unavailable | 0 | 0 |
| Maximum choice score, of eight texts | 8 | 6 |

The fixed screen required at least three intended strict directions for the
revised rule, fewer than four for the original, and the intended direction on
the implicit-choice pair. The revised rule produced two strict directions and
tied the implicit-choice pair, so the screen failed. Four constructed pairs
cannot establish generalization, explain the earlier saturation, evaluate
overall literary quality, or show better expert or player alignment. No
canonical scoring rule is changed.

All 16 serial requests completed; the original local command joined with exit
code zero, and all 16 saved native receipts were replayed before the prediction
file was frozen. That replay does not prove a single physical network
transmission per request. The [aggregate](aggregate.json) and
[analyzer](analyze.py) reproduce the counts from the separately retained private
prediction file. The analyzer requires its exact SHA-256 as an argument and
does not emit the stories, model notes or individual results. The predictions
are bound by SHA-256
`0f50f35f79ff39202341de8fcb415288cfddc90a2e3c7044721259712a732517`.
