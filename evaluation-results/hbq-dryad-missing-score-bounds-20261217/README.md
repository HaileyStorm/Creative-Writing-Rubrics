# Dryad missing-score sensitivity

On the previously exposed, selected 30-story development panel, CWR has 28 numeric scores and Oregon has 30. A saved post-result sensitivity asks what would happen if both missing CWR scores became numeric. It allows each missing score to take any value on the frozen 0–100 scale's 0.0001 grid and enumerates the 3,307 distinct coherent rankings, including ties. This is an outer relaxation: it does not establish that the missing rubric judgments could produce any particular score.

| Reader measure | Hypothetical complete CWR Spearman range | Oregon Spearman | CWR minus Oregon range |
|---|---:|---:|---:|
| Well written | −0.113 to +0.173 | 0.588 | −0.701 to −0.415 |
| Enjoyed | +0.039 to +0.247 | 0.516 | −0.477 to −0.270 |

The difference also remains negative using strict-reference-pair ordering credit: −203/860 to −23/172 for well written (430 strict pairs, five reader-mean ties), and −121/862 to −55/862 for enjoyed (431 strict pairs, four ties). These are separate extremes; the assignments that attain correlation and pair-credit extremes need not be the same. The score completions are hypothetical, not added observations. The existing missing requests remain missing and their original inconclusive dispositions remain in force.

This is a finite-panel sensitivity, not a sampling confidence interval or a general superiority claim. The panel was selected after partial model observation, reader means may share participants, execution conditions differ, and the broad numeric completions are not proven attainable under the frozen scorer. Neither this analysis nor the common-27 table establishes independent human confirmation, a causal explanation or a candidate promotion.

The [aggregate](aggregate.json) is a narrow projection of the previously saved result, bound by SHA-256. `project.py <private-result.json> <new-output.json>` regenerates it from that exact private source without exposing story-level data. The original analysis independently reproduced the published aggregate and the selected CWR/Oregon baselines; it did not re-run providers or re-establish every method's native provenance. A separate category enumeration matched the 3,307 weak orders and extrema. Private inputs and individual results remain local.
