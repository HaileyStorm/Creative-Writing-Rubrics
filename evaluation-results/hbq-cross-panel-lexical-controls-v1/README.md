# Simple text controls across three development panels

The relationship between lexical diversity and human reference differs across three already-examined panels. Its pooled Spearman correlation is **0.781** in 28 TTCW stories, **−0.018** in 51 PsychDepth stories, and **0.396** in 48 HANNA stories. Those references are, respectively, expert binary-criterion means, nonexpert readers' composite ratings, and annotation means for coherence. They are not the same outcome or interchangeable populations. This contrast cautions against treating a simple control's performance on one panel as evidence it will transfer to another; it does not identify why they differ.

| Panel / reference | Stories; within-group pairs | CWR or direct-model equal-group credit | TTR equal-group credit | Other controls |
| --- | --- | ---: | ---: | --- |
| TTCW expert criteria | 28; 22 across 10 plots | HBQ 0.933 | 0.867 | — |
| PsychDepth reader composite | 51; 110 across 10 premises | CWR 0.546 | 0.492 | word count 0.594; adapted PDS 0.603 |
| HANNA coherence | 48; 24 prompt pairs | direct baseline and child20 each 0.438 | 0.583 | word count 0.583; saved adjacent similarity 0.458 |

All are post-hoc or previously exposed development comparisons. TTCW's expert means are not direct preference ballots; PsychDepth's five readers recur across stories; HANNA's model arms are direct dimension scores, not a full CWR score, and its reference has six tied pairs. Grouping, score contexts, missingness, length and tokenization differ. Pair credit and correlations answer different questions. The rows are not a common leaderboard, independent replication, evidence of causality, or a promotion decision.

`python build_index.py --repo-root REPOSITORY_ROOT` checks and projects the three already-public aggregate JSON files. It does not regenerate their underlying analyses, read individual stories or ratings, or contact a model. See each linked source for methods, missingness and further limits: [TTCW](../hbq-ttcw-saved-distance-v1/README.md), [PsychDepth](../hbq-psychdepth-reader-alignment-v1/README.md), and [HANNA](../hbq-hanna-balanced24-development-v1/README.md).
