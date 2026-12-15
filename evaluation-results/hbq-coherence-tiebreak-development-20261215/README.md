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
