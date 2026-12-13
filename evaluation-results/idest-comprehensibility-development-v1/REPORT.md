# IDEST: comprehensibility development comparison

The CWR comprehensibility module ranked this IDEST sample less effectively than either a direct comprehensibility rating or inverse word count. It awarded near-ceiling scores and tied most pairs. This is a negative result for the module on this selected sample, not a whole-rubric quality result.

The IDEST material comprised 24 planned translated micro-stories, selected for comprehensibility and balanced by original language in the plan. The reference was IDEST's supplied per-story mean reader comprehensibility rating. The CWR arm evaluated comprehensibility with a single module; the direct comparator rated comprehensibility globally; inverse word count ranked shorter stories higher. These measures do not define literary quality.

The continuation completed 23 of 24 cases. Original case 1 remained held and missing; its reference mean was not opened. Of 276 planned pairs, 23 involved that missing case. The other 253 had predictions and references for all methods. Two of those pairs had equal reader means, leaving the same 251 strict-reference pairs for each row below. A matching rank earned 1, a predicted tie 0.5, and an opposing rank 0.

| Method | Matches | Predicted ties | Opposite rankings | Pair credit |
| --- | ---: | ---: | ---: | ---: |
| CWR comprehensibility module | 17 | 210 | 24 | 48.6% |
| Direct comprehensibility rating | 102 | 127 | 22 | 65.9% |
| Inverse word count | 137 | 1 | 113 | 54.8% |

CWR scored all 23 completed cases with recorded coverage of 100%. Scores ranged from 88.24 to 100 and averaged 98.98. Its 210 ties accounted for 83.7% of strict-reference pairs. Direct ratings ranged from 8 to 9; that arm also tied on 127 pairs, but separated more pairs in the same direction as the reader means.

The screening and translation conditions restrict the range and population represented. Pairs share stories, and the reader references do not identify independent rating events. Earlier source examples were seen, and exact reader presentation is unverified. The comparisons are descriptive development evidence; they do not establish a general comprehension result, an independent confirmation result, or a population effect.

Run `python -B reproduce.py` to recompute the pair partition and table from `aggregate-counts.json`. The counts were projected from the retained IDEST continuation aggregate (SHA-256 `f7989d13a797a06e05ec42f9237180b19ab9714991fd8d24a2eefbd6214d765e`). The package contains no reader-level or story-level values, model outputs, or individual text.

Source: [IDEST dataset article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9544016/).
