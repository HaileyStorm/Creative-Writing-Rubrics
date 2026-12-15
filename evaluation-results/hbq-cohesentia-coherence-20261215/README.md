# CoheSentia: a prospective coherence comparison

The frozen confidence projection ranked this source's stories more closely to
the holistic coherence labels than the canonical seven-criterion score, but
fell just short of the predeclared improvement screen and trailed a direct
coherence judge. It is not promoted as a result of this study.

The full 49-story published test split was scored with Sol/high before its
human labels were opened. All 98 planned scoring calls completed, and the
saved first-attempt receipts were checked before predictions were frozen.
Both model arms received the title and story. The candidate projection uses
the same seven saved judgments as the canonical score; it is an uncalibrated
confidence-based ordering, not a separate model vote or probability.

For the primary holistic labels, the 49 stories form 1,176 unordered pairs:
361 human-label ties are excluded, leaving **815 strict pairs**. Agreement is
1 for the same ordering, 0 for the opposite, and half credit for a model tie.

| Method | Pair credit | Correct | Tied | Opposite | Spearman |
| --- | ---: | ---: | ---: | ---: | ---: |
| Canonical seven-criterion score | 0.8534 | 649 | 93 | 73 | 0.7633 |
| Confidence projection | 0.9018 | 735 | 0 | 80 | 0.8070 |
| Direct coherence judge | 0.9141 | 740 | 10 | 65 | 0.8329 |
| Word count | 0.5785 | 469 | 5 | 341 | 0.1758 |

The predeclared screen required an improvement of at least 0.05 over canonical
**and** performance at least equal to the direct judge. The observed differences
were +0.0485 and −0.0123 respectively, so the screen failed on both conditions.
Paired story-bootstrap 95% percentile intervals were +0.0049 to +0.1048 and
−0.0614 to +0.0319, respectively. These conditional intervals resample stories,
not pairs, and do not account for shared readers or source selection.

On the secondary incremental-consensus labels, 754 strict pairs remain after
422 reference ties. Pair credit was 0.8641 canonical, 0.8926 projection,
0.9145 direct and 0.5749 word count. This compares both whole-story model
assessments to an incremental reader procedure; it does not reproduce that
procedure.

The canonical score put 24 of 49 stories exactly at its ceiling and two at
its floor. The projection had no exact endpoints but 23 near its ceiling;
the direct judge had three exact and 22 near its ceiling. “Near” means within
10% of the full scale, including exact endpoints. The holistic human consensus
also put 24 at its highest of five categories and four at its lowest. These
distributions and the 361 human ties matter when interpreting ranking credit.

## Exploratory diagnosis of score ties

After the human results were opened, we partitioned the 815 holistic human-distinguished pairs by the original canonical score and its agreement with humans. Each cell below is **correct / tied / opposite** relative to the human ordering. These pair groups share stories and are defined using the observed canonical score and human ordering; they are descriptive, not independent experiments.

| Pair group | Pairs | Canonical | Confidence projection | Direct judge | Word count |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both canonical scores at ceiling | 85 | 0 / 85 / 0 | 81 / 0 / 4 | 78 / 0 / 7 | 61 / 1 / 23 |
| Other canonical ties | 8 | 0 / 8 / 0 | 4 / 0 / 4 | 3 / 0 / 5 | 6 / 0 / 2 |
| Canonical strict order correct | 649 | 649 / 0 / 0 | 646 / 0 / 3 | 630 / 5 / 14 | 342 / 4 / 303 |
| Canonical strict order opposite | 73 | 0 / 0 / 73 | 4 / 0 / 69 | 29 / 5 / 39 | 60 / 0 / 13 |

The 24 ceiling-scored stories produced 276 within-group pairs: humans tied 191 and distinguished the 85 above. With half credit for model ties, the projection's total advantage over canonical was 39.5 pair credits; 38.5 came from the 85 ceiling ties. Its confidence ordering therefore mostly resolved ceiling ties in this sample while retaining most canonical errors. The direct judge and word count also did well in that ceiling subset. Word count's high accuracy on the canonical-error subset is a result of conditioning on those errors and does not imply it is the better overall judge; across all 815 pairs it scored 0.5785 against canonical's 0.8534.

This is a post-hoc, single-source explanation of the observed scores, not proof of causation, calibrated confidence or performance on new stories. Human consensus, story length and source construction can all affect the result. No new judgments or labels were collected, and the original prospective screen remains failed. [Aggregate](tie-diagnostic.json) · [Reproducer](tie-diagnostic.py): provide the already retained private study directory as `--source` and a fresh directory as `--output`. The script checks the frozen input hashes and identities and emits aggregate counts only.

## Scope and reproduction

[CoheSentia](https://aclanthology.org/2023.emnlp-main.324/) comprises short,
generated and manually cleaned stories assessed for coherence by trained
raters. Its test split is a source-distinct prospective comparison here, not
a guaranteed model-training holdout or evidence about overall literary merit.
Some paper examples were public before selection, exact prior exposure is
unknown, and title display in the human task was not established. Human
consensus values are the author's released ordinal labels; the exact weighting
behind them is not reconstructed. Shared rater effects, common stories and
the small test partition limit uncertainty and generalization. Both scoring
arms also ran under the recorded native instruction context; source-display
and prompt differences remain.

[PROTOCOL.md](PROTOCOL.md) is the pre-reference protocol, [aggregate.json](aggregate.json)
contains the complete aggregate and bootstrap results, and [analyze.py](analyze.py)
is the exact analysis source. For a private reproduction, place the retained
prediction and reference files plus `prepared-v1/plan.json` beside the script,
then run it with their recorded SHA-256 values in a fresh output directory.
The script verifies its inputs and writes `aggregate-v1.json`; individual
stories, predictions and reader values are not published here. The aggregate
alone verifies the published arithmetic but cannot independently reconstruct
the original source labels or native provider events.
