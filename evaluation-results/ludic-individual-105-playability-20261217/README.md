# Individual-expert comparison across three playability cohorts

This post-hoc sensitivity extends the [expert-mean comparison](../ludic-three-cohort-playability-20261217/README.md) to individual experts on the same 105/120 model-complete, reference-eligible backstories. Across 24 pseudonymous rater keys, 4,559 co-rated story-pair slots include 1,104 ties in the held-out expert's rating, leaving 3,455 strict slots on 1,624 distinct pairs. Each method uses the same strict slots; a method tie gets half credit. Equal-expert credit averages each expert key's individual pair credit, while pooled credit weights slots equally.

| Method | Agree | Tie | Oppose | Equal-expert credit | Pooled credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| CWR character-sheet score | 1,349 | 988 | 1,118 | 0.499 | 0.533 |
| Direct playability | 1,926 | 825 | 704 | 0.621 | 0.677 |
| Source LPI | 1,890 | 198 | 1,367 | 0.527 | 0.576 |
| Word count | 1,565 | 12 | 1,878 | 0.500 | 0.455 |
| Other-expert mean | 2,186 | 139 | 1,130 | 0.632 | 0.653 |

The other-expert comparison excludes the held-out rater, but the sets of other raters can differ between the two stories; each has at least two other ratings. The peer score combines several judgments and is **not a human ceiling**. Requiring the same other experts to have rated both stories leaves 3,095 strict slots and gives equal-expert CWR/direct/LPI/words/peer credits of 0.502/0.628/0.531/0.494/0.615. This narrower peer comparator has only one common other expert on 770 slots.

For the 579 strict same-generator slots (23 rater keys), equal-expert CWR/direct/LPI/words/peer credits are 0.465/0.606/0.421/0.496/0.578; there are 292 individual-reference ties. Within the final cohort alone, there are 148 strict same-generator slots across 21 rater keys: CWR 0.525 and direct 0.631. That differs from its expert-mean ordering, where CWR led direct on 168 strict same-generator story pairs. The two summaries use different pair eligibility, reference targets and weighting; the contrast does not by itself explain the disagreement or overturn the final cohort's failed prespecified screen.

A 4,000-draw bootstrap of held-out rater keys, conditional on the observed stories and fixed peer estimates, gives equal-expert direct-minus-CWR 95% intervals of [0.069, 0.174] overall and [0.074, 0.211] within generator. Direct-minus-peer intervals are [−0.072, 0.044] and [−0.044, 0.104], respectively. Rater keys are pseudonymous, raters and peer estimates overlap, and the stories share a source and game setting. These are descriptive intervals, not proof of equivalence to people or independent confirmation. CWR, LPI and direct grading also target different constructs; model and expert contexts may differ.

The [aggregate](aggregate.json) records all partitions and peer support. [analyze.py](analyze.py) regenerates it from the retained hash-pinned private data using `python analyze.py RESEARCH_ROOT OUTPUT_JSON`. It interprets individual ratings only for the 105 previously selected and projected items, reconstructs each saved expert mean and count, and reproduces the earlier 62-case individual-expert results before combining. No new model call or new reference item was opened. Raw texts, rater IDs and individual ratings remain private; this aggregate alone does not independently authenticate the source or runtime.
