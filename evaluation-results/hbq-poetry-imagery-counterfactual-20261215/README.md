# Poetry imagery: counterfactual development test

Asking a judge to imagine weaker and stronger alternatives produced more distinct scores but **did not improve agreement with readers on this small, previously examined panel**. The method earned the same pairwise agreement credit as the simpler direct rating and less than the existing six-question CWR diagnostic. This is a negative development result, not a change to the rubric.

We used the 26 poems in the 13 completed pairs from the [earlier matched imagery study](../hbq-poetry-imagery-matched-20261215/README.md); the entire previously failed pair remained excluded. For each poem, a current-account Sol/high judge was asked to quote an image, propose weaker and stronger alternatives that retained the scene, and rate the vividness of the **original** poem on a 1–7 scale. The alternative wording is hypothetical and may change meaning. Output admission checked that each nonempty quotation appeared verbatim in its poem, not that it supported the score or that the alternatives preserved meaning. All 26 calls and native receipts were retained and replayed before the comparison.

The exact [instruction](instruction.txt) and [response schema](schema.json) are included; the same surrounding task context and poem bytes as the earlier study were used.

The reference is the previously opened mean reader imagery rating. One of 13 pairs has a tied reader mean, leaving 12 strict-reference pairs. A matching model order earns 1, an opposing order 0, and a model tie one half. The pairwise comparator is the average across its two original presentation orders.

| Method | Agreement credit | Model ties |
| --- | ---: | ---: |
| CWR image-and-language diagnostic | 0.5417 | 11 / 12 |
| Individual direct vividness | 0.3750 | 3 / 12 |
| Two-order pairwise judge | 0.4167 | 0 / 24 presentations |
| Counterfactual imagery rating | 0.3750 | 1 / 12 |

The counterfactual method agreed on four strict pairs, disagreed on seven and tied one. On the 26 poems its ratings used four values: five 3s, nine 4s, eleven 5s and one 6; none reached the exact endpoints 1 or 7 or the inclusive outer 10% of that scale. All 26 responses provided a quotation. Its credit minus direct was 0.0000 and minus CWR was −0.1667. Descriptive 10,000-draw paired-pair bootstrap intervals were [−0.1667, 0.1667] and [−0.4583, 0.1250], respectively. They hold the reader means fixed and do not account for shared readers or population sampling.

The 26 poems and their reader ratings had already been examined before this method was designed. The samples are small and selected, methods differ in both prompts and contexts, and shared readers make pairs dependent. Although the counterfactual rating reduced model ties, it also introduced incorrect orderings. The study neither establishes why nor rules out improvements elsewhere. Its stated development screen required a plausible advantage over both CWR and direct scoring before independent testing; this result does not support that next step or promotion.

[`aggregate-v1.json`](aggregate-v1.json) holds the aggregate analysis and [`recount-v1.json`](recount-v1.json) the independently computed order counts. With both separately retained private study roots, `python -B analyze.py --study-root PATH --prior-study-root PATH --prediction-sha256 1364c09d71ed3abcf5a619ab460ff277cacad56051ebf277481a58673b6968f9` reproduces the aggregate and bootstrap, and `python -B recount.py --study-root PATH --prior-study-root PATH` independently reproduces the order counts. Neither script independently replays provider receipts. Individual poems, responses and reader ratings remain private.
