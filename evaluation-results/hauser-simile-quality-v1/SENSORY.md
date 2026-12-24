# Does a simile evoke senses specific to its source?

Freeze after [masked prediction](FIT.md) failed and before computing
sensory scores. Same opened 73 development candidates only. No other
human axes, reserve use, fitting, external processing or judge calls.

A replacement-only test is too sparse: both removed and added words
match the local [Lancaster norms](../../docs/visual-anchor.md) for only
10 candidates and 12 possible pairs from two sources. Instead compare
the whole literal sentence with words newly introduced in the rewrite.
This is not a measure of whether a poem needs the image.

Use the visual anchor tokenizer, folded case, straight apostrophes,
distinct types excluding like and as. Use only exact norm matches.
For each text take the mean six perceptual ratings over matched types
(auditory, gustatory, haptic, interoceptive, olfactory, visual). On the
rewrite side remove all types present in the literal before averaging.
No stemming, stoplist fitting or replacement for missing profiles.
Preflight: 66 eligible rewrites, 85 pairs from 19 sources before ties.

Primary: cosine to the actual source profile minus mean cosine to
the other 20 development sources. Higher predicts better quality.
This discounts generic similarity to any literal. Compare raw cosine,
mean of the six new-word profile values, peak single-word visual rating,
new matched type count, full rewrite length, Jaccard, HAUSER Quality,
KB relevance and BERTScore large on identical support. Compare source
specificity with each unrelated source substituted as the focus, keeping
the new-word set fixed; count within-source order reversals, ties and
unchanged strict orders over all 20 substitutions per strict pair.
This is context sensitivity, not repeat grading.

Use [original quality credit](PROTOCOL.md), including separate column
sensitivities and paired 10,000 source draws with seed 5505. Treat
absolute score differences ≤1e−12 as ties for floating-point profiles.
Require ≥15 strict-pair sources, primary ≥.60 and ≥.03 advantage over
all controls, with positive gains over raw cosine and sensory strength
on at least two individual rating columns, to consider a future test.
No automatic reserve access or scoring change.
