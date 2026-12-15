# OpenMEVA ROC: matched development comparison

On 38 comparable within-opening pairs, Creative-Writing-Rubrics (CWR) agreed with the source ratings more often than the direct overall rating or word count in this development sample. CWR supplied a score for 23 of 25 continuations; the direct rater supplied all 25 ratings but put 16 at its scale floor.

Five openings were selected by a fixed salted hash before the selected rating arrays were decoded. Each opening contributed five generated continuations. CWR evaluated each continuation with the opening as separate context, using its full short-story bundle. The direct comparator rated the opening and continuation on a 1–5 overall quality scale. Whitespace word count was a descriptive length baseline. Predictions were frozen before extracting the selected reference ratings. All 25 continuations had valid source rating arrays, with five entries each.

Within each opening, methods ranked pairs against the direction of the two source mean ratings. We excluded reference ties and missing predictions, credited a correct ranking as 1, a predicted tie as 0.5, and an opposite ranking as 0. We averaged credit equally across the five openings.

| Method | Matches | Predicted ties | Opposite rankings | Equal-opening mean credit |
| --- | ---: | ---: | ---: | ---: |
| CWR | 32 | 0 | 6 | 85.6% |
| Direct overall rating | 16 | 20 | 2 | 70.8% |
| Whitespace word count | 18 | 1 | 19 | 49.1% |

Of 50 planned pairs, none lacked a reference, four had tied references, and eight had no scored CWR prediction for at least one continuation. The primary common set therefore contained 38 pairs; the five opening denominators were 5, 9, 9, 6, and 9. Among the 46 pairs with strict reference rankings, CWR could rank 38, and the direct and length arms could rank all 46. Two CWR results were provisional rather than scored. All 25 passed the scorer's hard gate. The 23 CWR scores had 23 distinct values and none at 0 or 100; the 25 direct ratings used two distinct values, with 16 at 1 and none at 5.

The preselected candidate was an offline projection from the same saved CWR verdicts. The projection first reproduced the baseline and then changed none of the 25 cases. The two-CWR-arm comparison had 38 common pairs; the separate four-method comparison also had 38. In both, candidate and baseline were at 85.6% equal-opening mean credit (difference: 0.0 percentage points). This parity describes a sample in which the projection made no changes; it does not test whether its changes improve rankings on other samples.

This is development evidence. Earlier source examples were seen and their opening identities were not mapped, so the selected set cannot be called unseen confirmation. Pairs share continuations and come from only five openings. Source rating arrays do not establish distinct or independent readers; exact display conditions, training exposure, and source-use conditions were not independently established. Direct and rubric scoring differ in construct and scale, and 38 complete pairs do not represent the eight with provisional CWR scores. These results do not establish human reliability, a population effect, or grounds to promote the candidate.

Run `python -B reproduce.py` to derive the table, denominators, candidate contrasts, and availability summary from the staged aggregate counts. The bundle contains no individual ratings, model scores, story text, or opening identifiers.

Source: [OpenMEVA paper](https://aclanthology.org/2021.acl-long.500/) and [author repository](https://github.com/thu-coai/OpenMEVA). The paper describes quality-control filtering of rating assignments, so the retained references are conditional on that process. The saved aggregate counts reproduce the reported arithmetic; reproducing the original model judgments requires the separately retained private inputs and receipts.

## Post-hoc direct-first comparison

On the same 38 strict-reference pairs, a direct-first rule uses the direct overall rating when it differs and the saved full CWR score only when the direct ratings tie. It gives **83.3%** equal-opening credit (31 matches, no ties, seven oppositions), compared with **85.6%** for CWR alone and **70.8%** for the direct rating. Breaking direct ties by favoring the longer continuation gives **74.4%**. The direct-first/CWR rule is lower than CWR by 2.2 percentage points on this sample; it resolves the 20 direct ties but preserves direct's strict orders. CWR scores are already distinct on these pairs, so CWR-first with direct as a tie-break would be identical to CWR alone.

This rule was selected after the references were opened and reuses the existing model judgments. It evaluates overall quality against the source's overall-quality references, not coherence-specific judgments. The 38 pairs draw on at most 23 scored continuations and only five openings; the same reference, selection, missingness and rater limits above apply. It is not an independent test, new vote or evidence that the hybrid generalizes. The two missing CWR cases remain excluded.

[Aggregate](direct_tiebreak.json); with the retained private prediction and selected-reference files, reproduce using `python -B direct_tiebreak.py --study-root <private-study-root> --output <new-file.json>`. The script checks their exact frozen hashes and reproduces the original CWR pair counts before calculating the exploratory blends.
