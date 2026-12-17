# Playability: which expert question aligns with the scores?

This post-result, exploratory analysis reuses the 105 model-complete cases in the [three-cohort playability comparison](../ludic-three-cohort-playability-20261217/README.md). The experts also rated openness to future play, dramatic tension and unresolved conflict, and the extra preparation work required. All 105 cases had at least three valid distinct ratings for each item. For each question, methods are compared on the same eligible stories and strict expert-mean pairs, awarding half credit for model ties.

| Expert question | Pair scope | Strict pairs | CWR | Direct playability | Source LPI | Word count |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Openness | All generators | 5,110 | .506 | .625 | .573 | .477 |
| Openness | Same generator | 997 | .471 | .522 | .492 | .532 |
| Conflict | All generators | 5,148 | .508 | .621 | .580 | .485 |
| Conflict | Same generator | 992 | .452 | .479 | .487 | .501 |
| **More** preparation burden | All generators | 5,198 | .490 | .329 | .389 | .539 |
| **More** preparation burden | Same generator | 1,007 | .547 | .488 | .495 | .490 |
| Overall playability | All generators | 5,170 | .527 | .676 | .590 | .483 |
| Overall playability | Same generator | 994 | .464 | .555 | .495 | .511 |

Higher preparation burden means **more work for a game master**, not better quality. The pooled direct-playability credit of .329 against more burden is equivalent to .671 for ordering *less* burden; the within-generator equivalent is .512. Reference ties excluded from the all-generator comparisons are 350, 312, 262 and 290 respectively, and 68, 73, 58 and 71 within generator. The [aggregate](aggregate.json) includes method ties and reverse orders for every comparison.

Direct playability has the strongest pooled association with expert openness and conflict here, but its advantage narrows substantially within generator. These are different constructs; shared expert raters, dependent pairs, selected cases, cross-run differences and prior examination of overall outcomes prevent causal conclusions, independence claims or promotion. No intervals are estimated for these exploratory additional questions. No new model judgment or human label was created.

The source expert questions and polarity are described in the [LudicMetrics paper](https://www.mdpi.com/2076-3417/16/19/9966). Independent recount matched all four pooled reference partitions and all pooled method counts; the Q1–Q3 within-generator arithmetic was checked but not independently recounted. Both overall partitions exactly reproduce the earlier published analysis. The [analysis plan](PLAN.md), [original local analyzer](analyze-local.py) and aggregate preserve this run's method; the analyzer uses local absolute paths and retained private input files, so it requires path adaptation outside the original workspace. The prior published aggregate has SHA-256 `e2db9b862579e39eff4b2f111ce58c633c38285d3390de6e09e95facab2aa3e3`; verify it before rerunning, since the original analyzer does not pin that separate file. Individual ratings, stories and model outputs remain private. The source archive's entire 120-record story metadata member was decoded during this analysis; no text was printed, graded or sent to a provider. This exceeded the intended metadata-minimization boundary, as documented in the [exposure note](EXPOSURE-DEVIATION.md).

A [portable analyzer](analyze.py) can reproduce the aggregate with `python analyze.py RESEARCH_ROOT OUTPUT_JSON`, where `RESEARCH_ROOT` contains the retained private study directories. It checks the previous published analyzer and aggregate hashes and recreates the original aggregate byte for byte. As in the original run, it decodes the source story metadata member; use it only where those source inputs are authorized. The original local analyzer is retained for provenance.
