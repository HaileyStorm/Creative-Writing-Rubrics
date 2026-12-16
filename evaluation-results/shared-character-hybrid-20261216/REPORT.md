# Direct-first tie-breaks on reader clarity

This post-hoc comparison asks whether rubric-based scores can resolve ties in a direct clarity judgment. It reuses the same 12 selected five-sentence Shared-Character Stories and previously opened reader-clarity references as the [earlier matched comparison](../shared-character-clarity-development-v1/). The source panel is small and deliberately balanced across four story conditions; pairs share stories and may share readers.

Among 66 story pairs, one reader-mean comparison tied. On the remaining 65, a correct direction earns one point and a prediction tie earns half a point.

| Method | Correct | Tied | Opposite | Pair credit |
| --- | ---: | ---: | ---: | ---: |
| Direct clarity score | 41 | 19 | 5 | 101/130 = .7769 |
| Direct, then full CWR on ties | 52 | 0 | 13 | 52/65 = .8000 |
| Direct, then seven-leaf confidence on ties | 54 | 0 | 11 | 54/65 = .8308 |
| Direct, then longer text on ties | 52 | 0 | 13 | 52/65 = .8000 |
| Full CWR alone | 48 | 0 | 17 | 48/65 = .7385 |
| Seven-leaf confidence alone | 51 | 0 | 14 | 51/65 = .7846 |
| Longer text alone | 36 | 4 | 25 | 38/65 = .5846 |

Each direct-first rule retains the direct order when it is strict and uses its named comparator only for the 19 ties. The seven-leaf rule gains 2/65 over the length tie-break on these pairs. The compared direct, full-CWR and seven-leaf prompts have different scopes, and the confidence projection is not calibrated. This is an outcome-informed development analysis, not an independent test, a demonstration of general quality improvement, or a change to the default rubric. Scores on dependent pairs should not be treated as 65 independent observations. A prospective test on new, suitable reference data remains necessary.

The private source-bound analyzer checked the original selection, matched story hashes, joined prediction freezes and source reference hash, and reproduced the earlier published direct, full-CWR and seven-leaf credits before calculating these rules. It decoded the complete source reference CSV locally; no individual source texts, judgments or ratings are published here. The local analyzer SHA-256 is `92f00e3788983441ca9d368a8f9bf5d793a9cb9eec2fc1c14ba326fa18cf0c45`; its aggregate is `60bf99a283a61fa862a4312645eab8495face2d3c0168c9d47a073a952a436e6`. The accompanying arithmetic checker verifies the published counts, not the private input joins or model provenance. No new grading request or human judgment was made.
