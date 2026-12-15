# Coherence: direct-first tie-breaks across exposed panels

A CWR-based tie-break can improve a direct coherence judgment when the direct judge gives equal scores, but the effect is inconsistent and sometimes a simple length tie-break does as well. This retrospective comparison does not establish a release-ready improvement.

The rule keeps the direct 1–5 ordering whenever it is strict. When two direct scores tie, it orders them by either the local-sequence criterion’s confidence-derived value or the full seven-criterion confidence projection. If that value is unavailable or equal, the model tie remains. The length control favors the longer story on direct-score ties. All comparisons use the same previously saved judgments and same strict human-reference pairs. A matching order earns 1, an opposite order 0, and a predicted tie 1/2.

| Previously exposed panel | Stories; strict human pairs | Direct | Direct then local | Direct then full CWR | Direct then longer |
| --- | --- | ---: | ---: | ---: | ---: |
| CoheSentia, trained-rater holistic coherence | 49; 815/1,176 | 0.9141 | 0.9092 | 0.9153 | 0.9141 |
| CoheSentia follow-up, same source | 32; 401/496 | 0.8329 | 0.8479 | 0.8529 | 0.8454 |
| Plot-guided ROC, five-reader mean plausibility | 40; 718/780 | 0.7890 | 0.8642 | 0.8433 | 0.8071 |
| Next Chapter, crowd | 47/48; 61 strict pairs, 12 contexts | 0.7889 | 0.8000 | 0.8000 | 0.7972 |
| Next Chapter, in-house | 48/48; 68 strict pairs, 12 contexts | 0.7639 | 0.7319 | 0.7722 | 0.7750 |

Next Chapter credits average contexts equally; the other rows average strict pairs. CoheSentia and Plot-guided human ties are excluded; 361, 95 and 62 pairs respectively are tied in the human reference. The aggregate also includes the shorter-first tie-break, standalone length controls, and correct/tied/opposite partitions. The tie-breaks add no new model call and apply only where direct scores tie. Local sequence is extracted from the seven-question CWR assessment, not independently prompted; the confidence projection is a heuristic, not an established probability.

The full CWR tie-break is numerically above direct in all five rows, but the differences are small in four and the longer-story control equals or exceeds it in some rows. The 32-story follow-up was originally run with a preregistered +0.02 gain screen: its gain was 8/401 = 0.0199501 and the screen failed. The local tie-break is strongest on Plot-guided but below direct on the first CoheSentia and in-house Next Chapter panels. These different sources and populations do not establish a stable general improvement.

All five panels and labels were already examined when this cross-panel analysis was designed. The follow-up had a prereference frozen *full-projection* rule and screen, but the present local-criterion and cross-panel comparisons are post hoc. Stories, pairs, readers and some source conditions are shared; the Next Chapter source’s released scalar aggregation is unspecified. The measures and prompts differ, and no causal, calibrated, population-wide, independent-confirmation or promotion claim follows. A genuinely unused source and an independently frozen decision rule are needed before adopting either tie-break.

[aggregate.json](aggregate.json) records the partitions and equal-context credits; [recount.json](recount.json) checks them using a separate tuple-order implementation while reusing the score-projection loader. With the retained private study directories, run `python -B analyze.py --visual-root <visualization-root> --output <new-aggregate.json>` and `python -B recount.py --visual-root <visualization-root> --output <new-recount.json>`. The recount does not independently authenticate native receipts or human references. No individual stories, model judgments or reader ratings are published here.

## Sensitivity to individual stories

The full CWR tie-break's gain over direct coherence was positive after removing each of the 32 follow-up CoheSentia stories (range +0.0107 to +0.0267) and each of the 40 Plot-guided stories (+0.0462 to +0.0632). In the original 49-story CoheSentia panel, the corresponding gain ranged from -0.0006 to +0.0026; removing one story reversed its sign. Against direct-then-longer, the follow-up gain ranged from -0.0134 to +0.0161, and the Plot-guided gain ranged from +0.0161 to +0.0494. In the latter panel the human target is plausibility, not a pure coherence rating.

These are descriptive leave-one-story-out checks of the same exposed data, not confidence intervals or independent replication. Each removal also removes all pairs involving that story; it does not address repeated raters, other dependencies, source selection or the post-hoc choice of rule. Next Chapter's context-grouped panels are not included in this particular check. The original prospective follow-up screen still failed, and no candidate is promoted.

[leave_one_story.json](leave_one_story.json) contains exact counts and differences. To reproduce with the retained private inputs, run `python -B leave_one_story.py --visual-root <visualization-root> --output <new-file.json>` from this directory. The script reuses the existing source binding and projection code; it does not independently verify model or human provenance.

## Sign-preserving confidence sensitivity

The published confidence projection maps a YES to confidence `c` and a NO
to `1-c`, so confidence below 0.5 can reverse the verdict's apparent direction.
As a post-hoc alternative, we mapped YES to `(1+c)/2` and NO to `(1-c)/2`,
retaining the original weights and excluding unassessed questions. These are
heuristic ranking values, not calibrated probabilities; zero confidence maps
either verdict to 0.5.

| Exposed panel | Existing projection | Sign-preserving alternative | Direct |
| --- | ---: | ---: | ---: |
| CoheSentia, 49 stories / 815 strict pairs | 0.9018 | 0.8994 | 0.9141 |
| CoheSentia follow-up, 32 / 401 | 0.8504 | 0.8454 | 0.8329 |
| Plot-guided, 40 / 718 | 0.8071 | 0.8071 | 0.7890 |
| Next Chapter crowd, 47 cases / 12 contexts | 0.7833 | 0.7833 | 0.7889 |
| Next Chapter in-house, 48 cases / 12 contexts | 0.7472 | 0.7472 | 0.7639 |

The sign-preserving alternative did not improve these rank comparisons.
Among the 1,366 assessed criterion judgments, none had confidence at or
below 0.5, so these data do not exercise the reversal case that motivated
the alternative. The 95 Next Chapter cases are compared by equal-context
mean, as in the original study; the other panels use strict-pair credit.
Pairs share stories and readers, the panels and outcomes were already exposed,
and the alternative was chosen after earlier results. This is not independent
confirmation or a basis for changing the scoring rule.

[Aggregate](confidence-sign-screen.json); with the retained private study
directories, reproduce with `python -B confidence_sign_screen.py
--evaluation-root <evaluation-results> --visual-root <visualization-root>
--output <new-file.json>`. The loader verifies the earlier source and its
frozen prediction, score and reference hashes. No source text, individual
judgments or reader ratings appear in the aggregate.
