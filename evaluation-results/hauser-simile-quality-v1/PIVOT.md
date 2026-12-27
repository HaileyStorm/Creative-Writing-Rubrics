# Does one word carry the comparison?

Development analysis after seeing [mean fit and its controls](README.md).
Use only the same saved [masked predictions](FIT.md) and three quality
columns. No additional model calls or reserve analysis. Mean prediction
without source earned .355; reversing that scale gives a strong, post-hoc
surprise baseline. Do not count this as a new discovery.

For each added word subtract each comparison log probability from the
actual-source log probability. Take the lesser gain: both unrelated
sentences must do worse for this gain to be positive. Take the maximum
across added words as the pivot score. A comparison may rest on just
one word. This is a prediction contrast, not a verified image span.

Primary: restrict to pairs where both rewrites have added words. Compare
against earlier mean fit, mean of lesser gains, maximum of average gains,
mean and maximum source-free surprisal (negative log probability),
number of added words, HAUSER Quality, BERTScore large and Jaccard.
Use [original equal-source quality credit](PROTOCOL.md), exact ties,
10,000 paired source draws at seed 5505. Count rescues, losses and
ties relative to mean fit. Report separately pairs where both rewrites
have at least two additions (aggregation possible on both sides) and
pairs with equal positive counts (control for opportunities to peak).
Also show all nonempty pairs by individual quality column.

Require ≥15 strict sources, ≥.60 credit, ≥.03 lead over every control,
positive gains over mean fit and mean surprise in both restricted slices
(≥5 strict sources each) and on at least two individual columns to plan
further validation. No reserve use or promotion on this screen.
