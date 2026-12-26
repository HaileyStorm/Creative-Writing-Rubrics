# Does the less-familiar result survive a change of readers?

Freeze this sensitivity test after seeing development means and the
original 2,238-pair result. [OSF df_apt.csv](https://osf.io/download/hwk8g/)
SHA-256 `f828315f08918b77acd2edc0c7763f9f40c38a73ec3e9a4429b2e868e4dd7d12`.
The development join, rating support, condition counts and agreement
with published means were checked before design. Keep the 157 reserve
items excluded before converting ratings; use no demographics.
Context 1 supplies a complete 25-reader panel on 143 items. Use the
same frozen model scores and published contextual familiarity throughout.

Sort reader identifiers as strings. For each of 4,000 NumPy default_rng
permutations (seed 20261226), let 12 readers select pairs where the
less familiar expression is strictly more apt by mean rating. Separately
select the opposite subset. Drop familiarity ties and selector ties.
On each subset, measure how often the other 13 agree, tie or reverse.
Report credit against **all strict test-panel orders in the subset**,
including reversals. Give half credit for prediction ties. Compare
context lift with sentence and isolated prediction, sentence length,
the published concreteness and familiarity scores and replay of the
selector order. Include all pairs without selection as a control.

Report mean counts and mean split credits, paired lift differences and
central 95% split ranges, recording unsupported splits. Fix the items
and familiarity reference. Splits overlap; ranges measure sensitivity
to who judges, not population uncertainty. This is neither independent
confirmation nor repeated grading. No selection of a new recipe,
promotion or reserve opening.
