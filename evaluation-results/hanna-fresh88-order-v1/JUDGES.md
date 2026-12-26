# Fresh88: do the historical full scores agree on the better story?

Freeze after the direct and mapped comparisons and inspecting historical
projection schemas, scale minima and group sizes. This is descriptive
reuse, not a new independent confirmation. Use [the paired historical
projection](../hbq-human-alignment-supplemental-providers-fresh88-baseline-v1/README.md)
and its bound [primary source](../hbq-human-alignment-v3-fresh88-analysis-v1/README.md).
Exclude all eight Human rows. For each of 80 generated stories take the
sum of all three ratings on each of six dimensions, checking agreement
with the stored overall mean. Compare exact sums to avoid false ties or
false distinctions from floating means.

Use within-prompt orders only. Report each judge separately against
readers. For the matched 19 compare full scores with the six-dimension
means from the parent and child prompts on each judge, plus longer-first
and constant controls. Keep the same numeric scores and incomplete-cell
rules as before; report the 16 fully covered direct stories separately.
Do not pool judges or claim equal prompt, budget or runtime.

Give half credit for predicted ties on strict reader orders, equal weight
per eligible prompt. Report 10,000 paired prompt bootstrap ranges and
omit-one-prompt sensitivity with the ordering analysis seed. For each
method with two judges report raw strict agreement, reversals, single
and double ties, correct and wrong together, net per strict comparison,
mean absolute judge distance as percent of range, and exact endpoints.
Use 0–100 for full scores and 0–5 for direct means. Include singletons
in distance and endpoint counts only. No new grading, reserve or selection.
