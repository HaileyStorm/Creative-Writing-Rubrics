# PsychDepth: comparisons within and across writing strategies

On the 47 pairs of stories written using the same strategy, CWR ranked stories near chance against readers' psychological-depth ratings. Adapted PDS and even word count did better. The gap was smaller when the two stories used different strategies. This is an exploratory split of existing judgments, and the uncertainty in the difference is substantial.

## Matched reader agreement

All comparisons use stories based on the same premise. The source labels are `plan_write` and `writer_profile`. Both strategies appear across five generators. All 51 selected stories are model-generated. Reader targets average authenticity, empathy, engagement, emotion provoked and narrative complexity for each of five recurring readers, excluding human likeness. For each reader and story pair, matching directions receive 1, opposite directions 0 and a tie on either side ½. These are derived orderings, not direct preference votes. Each premise receives equal weight after averaging over its available pairs and readers. Each split contains all ten premises.

| Pairs | Stories | Pairs / reader slots | Reader ties | CWR | Adapted PDS | Effect | Mechanics | Words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 51 | 110 / 550 | 29 | .5457 | .6030 | .6240 | .3800 | .5943 |
| Same strategy | 49 | 47 / 235 | 12 | .5057 | .6207 | .6122 | .3717 | .6370 |
| Different strategies | 51 | 63 / 315 | 17 | .5782 | .5943 | .6336 | .3901 | .5798 |
| Same strategy, different generators | 49 | 46 / 230 | 12 | .5089 | .6194 | .6164 | .3672 | .6400 |
| Different strategies, different generators | 51 | 57 / 285 | 17 | .5708 | .5917 | .6314 | .3761 | .5707 |

The last two rows exclude seven same-generator pairs; only one of those also shares a strategy. These data cannot isolate a strategy effect at fixed generator. The first row cannot generally be reconstructed by averaging split credits with global pair counts, because the pair mix varies by premise.

The canonical score and word count tied on no pairs. PDS tied on 11 same-strategy and 20 different-strategy pairs. Effect tied on 7 and 9 respectively, mechanics on 7 and 8. A metadata-only check that always prefers writer-profile stories scored .5276 across strategies; it ties by definition within strategy. It is not a quality measure.

## How much larger is the gap within strategy?

| Comparator minus CWR | Same strategy | Different strategies | Difference of gaps, 95% interval |
|---|---:|---:|---:|
| Adapted PDS | +.1150 | +.0162 | +.0988 [−.0386, +.2626] |
| Word count | +.1313 | +.0017 | +.1297 [−.0410, +.3183] |
| CWR effect domain | +.1065 | +.0554 | +.0511 [−.1368, +.1874] |

The same-strategy PDS advantage stays positive when omitting any one premise (+.0833 to +.1481), but its joint premise/reader interval is −.0357 to +.2457. Omitting same-generator pairs leaves a difference of PDS gaps of +.0896 [−.0568, +.2634]. The direction is consistent in these sensitivities; the magnitude and even the population sign remain uncertain.

Effect and mechanics are observed domain points divided by nominal points from the original full assessment. They omit overall penalties and can differ in applicability. Their separation suggests that an overall craft score can hide information relevant to readers' experience. Mechanics by itself is a poor proxy for psychological depth; this does not demonstrate that removing mechanics improves general writing assessment. The effect domain also trails length on the same-strategy subset. A future comparison should match strategy and account for length before interpreting a difference as psychological insight.

## Scope and reproduction

The [aggregate](strategy-v2.json) includes all comparator ties, paired intervals, leave-one-premise ranges and input commitments. The [analyzer](analyze.py) uses the 51-story current-runtime development subset (51/61 stories, 110/158 planned pairs, 550/790 reader slots). It checks source identities and original prediction and score hashes, decodes ratings only for the selected story IDs, and reproduces both original overall CWR and PDS composite credits. Word count uses Unicode word runs after case folding. No stories or individual ratings are distributed. From the folder containing the script, with Python and NumPy and an unused output path:

```text
python -B analyze.py --visual-root <retained-private-root> --output <new-aggregate.json>
```

Intervals are unadjusted 95% percentiles of 10,000 crossed draws of premises and reader identities with replacement (seed 20261223), sharing the same draws across comparisons and holding story sets and predictions fixed. The leave-one-premise ranges are descriptive. The panel is exposed and selected, readers recur, and story pairs overlap. Strategy, generator, length, historical presentation, encoding and prompt differences are not experimentally controlled. This analysis collected no new judgments, tests no independent cohort and changes no scoring rule.
