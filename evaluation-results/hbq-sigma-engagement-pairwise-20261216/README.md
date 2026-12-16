# Sigma engagement: paired-judgment development comparison

The two-order pairwise judge did **not** pass its exploratory screen on this previously examined development sample. Against existing reader-mean engagement ratings, its equal-prompt agreement credit was **0.48**, compared with **0.52** for the direct engagement rating, **0.46** for the CWR voice-pull criterion, and **0.50** for word count. The paired method was 0.04 below direct, rather than the required 0.05 above it, and was below word count.

| Method | Agree | Either reference or prediction tied | Oppose | Prediction ties | Equal-prompt credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two-order paired engagement | 10 | 4 | 11 | 3 | 0.48 |
| Direct 1–5 engagement | 4 | 18 | 3 | 17 | 0.52 |
| CWR voice-pull leaf | 5 | 13 | 7 | 13 | 0.46 |
| More words | 12 | 1 | 12 | 0 | 0.50 |

All **25 planned pairs** across five prompt groups had both judgments and all matched baseline and reference values; one reader-mean pair tied. A reference or model tie earns half credit, agreement earns one and opposition zero. The “prediction ties” column overlaps the “either tied” column; the latter is the exclusive pair-accounting category. Each group contributes five pairs, and credits weight the five groups equally. The CWR leaf is not a full-rubric score.

Each pair was judged in both presentation orders. The two strict choices agreed on **22 pairs** and reversed on **three**; the pre-specified rule treats each reversal as a tie. There were no missing, unassessable or explicit-tie orders. This is descriptive order sensitivity, not an estimate of model reliability across repeated runs.

As a separate sensitivity, matching identical source reviewer labels across each pair yielded 125 pair/label slots, including 24 reference ties. Equal-prompt credits were **0.500 paired**, **0.504 direct**, **0.476 CWR**, and **0.512 words**. Identical pseudonymous labels are not verified as the same person across passages; slots reuse passages and prompts and are not 125 independent observations.

## Order and prompt sensitivity

Among the three order reversals, the judge selected the first-position passage in both presentations once and the second-position passage in both presentations twice. Across all 50 presentations it chose the first position 24 times and the second 26; this small, paired sample does not establish the absence of position bias. The 22 other pairs retained the same passage in both orders.

The observed paired-minus-direct credit difference was −0.04. Leaving out each entire prompt group in turn gives a range of **−0.125 to +0.075**; the sign changes. A 10,000-draw paired bootstrap resampling the five prompt groups gives a descriptive 95% range of **−0.28 to +0.18**. The corresponding paired-minus-CWR range is [−0.16, +0.20], and paired-minus-word-count is [−0.12, +0.06]. These are post-hoc, small-cluster sensitivities conditional on the selected prompts and existing reader ratings; they do not resample readers, other texts or model runs, establish a population interval, or change the failed prospective screen.

[Aggregate](order-sensitivity-v1.json); with the retained private study files, run `python -B order_uncertainty.py --study-root <private-study-root> --output <new-file.json>`. It reads the previously examined source ratings and frozen predictions, verifies their hashes and reproduces the published baseline credits; it emits only aggregate counts. No new model or human judgments were collected.

## Design and limitations

The [Sigma Creative Writing & Metrics dataset](https://huggingface.co/datasets/sigma-ai-research/creative_writing/tree/10693dc3a0d592312ad91c7b2d98fad18c82a239) supplies human-written excerpts and reader reviews. This comparison reuses 25 passages in five prompt groups whose ratings and previous baselines were already examined. A fixed hash order connected each group's five passages in a cycle before the new pairwise predictions; both orders produced 50 distinct requests. Grading used current-account Sol/high with tools disabled and one attempt per request. The original process joined successfully and all 50 retained receipts were replayed before this aggregate was computed. Local receipt replay is not backend authentication.

The screen was set after those earlier references and baseline outcomes were exposed, but before the new pairwise judgments: at least 20 matched pairs from four groups, paired credit at least 0.05 above direct and at least as high as CWR and word count. It failed. The source omitted the original premise, so model and human contexts differ. The CWR binary leaf, direct rating and pairwise prompt also measure related but nonidentical constructs. Five shared prompts, repeated passages and uncertain reviewer identity preclude treating pairs or slots as independent replications. This development result is not independent confirmation, a full-CWR evaluation, or grounds to promote a new rule.

The [aggregate](aggregate.json) retains the exact source and frozen-prediction commitments, matched counts, order categories, sensitivity and failed screen; it contains no individual responses, reviews or stories. [reproduce.py](reproduce.py) validates the public pair partitions, credits and decision rule from that aggregate; it does not reproduce the private source join, provider call or individual judgments. The frozen-prediction SHA-256 is `9157f68bcbd3b0852e754b97c6878c26854a0a15aca6240e7230d32036805097`; the aggregate SHA-256 is `f9bad4e4d2935eb3a0ec4e6b4fe1b4822161ab46ff5456090b812ddbeb04d6b5`. Private texts, source reviews and individual predictions remain local.
