# Chaudhuri near-length poetry: lexical controls

On 52 near-length pairs, direct vividness had higher ordering credit than both fixed lexical controls. Its lead over source DSI was **+0.1923**, but the conditional interval crossed zero. Reversing the direction of lexical diversity (LD) after looking at the results gives **0.7404**, above direct’s **0.7019**. That reversal is a direction sensitivity, not a validated comparator.

This supplement reuses the same 25 Chaudhuri poems, frozen model scores, and previously interpreted reader means. The original analysis compared 299 strict pairs (one reader-mean tie). The near-length rule keeps pairs for which the longer poem is at most 10% longer than the shorter, using frozen word counts (`10 × longer ≤ 11 × shorter`). All 52 near-length pairs had different reader means; 5 were exactly the same length. The original feature values and outcomes were already available when this supplement was designed. The fixed rule for both supplied lexical scores is “higher predicts more vivid.” It is a descriptive heuristic, neither trained here nor justified as a universal direction. Correct order earns 1, a method tie ½, and opposite order 0.

| Method | Full-panel credit | Near-length agree / oppose / tie | Near-length credit | Conditional 95% interval: direct minus method |
| --- | ---: | ---: | ---: | ---: |
| Direct vividness | 0.7425 | 28 / 7 / 17 | 0.7019 | — |
| CWR imagery | 0.4548 | 12 / 17 / 23 | 0.4519 | [+0.0244, +0.4531] |
| Word count | 0.7107 | 21 / 26 / 5 | 0.4519 | [+0.0116, +0.5000] |
| Source DSI, higher first | 0.5251 | 22 / 21 / 9 | 0.5096 | [-0.0715, +0.4417] |
| Source lexical diversity (LD), higher first | 0.2742 | 13 / 38 / 1 | 0.2596 | [+0.2187, +0.6471] |

The bootstrap resamples poems with replacement and weights a pair by the product of its poems’ multiplicities; it uses 10,000/10,000 valid draws (seed 20261217) and holds the observed reader means fixed. The intervals do not resample readers, address prior exposure, or show a population advantage. No interval is supplied for the post-hoc reversed direction. Length matching is a restriction on observed counts, not a causal control for length or other differences. The pairs share poems, and this selected panel provides neither independent confirmation nor a reason to promote a scoring change.

[Public aggregate](aggregate.json) · [Reproducer](reproduce.py). With the retained aggregate, run `python reproduce.py --source <retained-aggregate.json> --check` to verify the public files byte for byte. The public package contains no poem text, individual scores, or reader IDs. The projection does not reopen private inputs or rerun grading.
