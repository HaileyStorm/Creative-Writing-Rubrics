# Simple controls for the direct-first tie-break

Two retrospective comparisons asked what happens when a direct rating ties. Using the experimental CWR confidence projection as a tie-breaker did not outperform simpler tie-breakers in these samples:

| Previously evaluated panel | Direct then CWR | Direct then shorter text | Direct then Flesch |
| --- | ---: | ---: | ---: |
| IDEST: 70/72 stories, 368 strict within-language pairs, equal-language credit | 68.54% | 69.94% | Not measured |
| CLEAR: 30/30 excerpts, 435 strict pairs | 47.36% | 50.69% | 57.01% |

For IDEST, direct-then-CWR minus direct-then-shorter was −1.40 percentage points, with a conditional story-bootstrap interval of −10.60 to +8.45 points. For CLEAR, the differences were −3.33 points versus direct-then-shorter and −9.66 points versus direct-then-Flesch, with conditional passage-bootstrap intervals of −19.28 to +12.95 and −20.69 to +0.59 points. All intervals include zero. Flesch alone scored 62.53% on CLEAR; appending it after direct is not evidence that the combined rule is better.

The shorter-text control ranks the shorter item first only when direct ratings tie; Flesch uses higher reading ease on those ties. Credit is one for a correct ordering, half for a tie and zero for the reverse. An independent calculation reproduced all control partitions and prior method partitions; it did not rerun the bootstrap.

The comparisons were chosen after outcomes were available, use dependent pairs from previously examined sources, and condition on observed reference means or estimates. IDEST uses reader-reported comprehensibility of screened translations; CLEAR uses teacher-fitted estimates of student reading ease. Their difference does not identify the cause of the contrasting patterns or validate general writing quality. Two IDEST cases remain held. These results do not establish either general superiority or equivalence of CWR and the simple controls, and they do not justify promoting the hybrid. See the original [IDEST](../idest-direct-tiebreak-20261217/README.md) and [CLEAR](../clear-direct-tiebreak-20261217/README.md) sensitivities.

`project.py` reproduces the public aggregate from the two hash-pinned private aggregate files. No individual texts, model outputs or reader records are published; no new provider calls or human reference data were used.
