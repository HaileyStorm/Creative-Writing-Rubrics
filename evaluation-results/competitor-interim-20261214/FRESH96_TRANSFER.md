# Does preserving pair differences help beyond a transferred rating level?

Retrospective design after Fresh96 ratings, rankings and aggregate
errors were opened. No untouched confirmation. The [Fresh88 check](../hanna-fresh88-order-v1/README.md)
suggests lower errors can persist after removing story identity. Here
the 32 Fresh96 texts and 16 prompts have no exact UTF-8 hash match in
the 88-record development archive. Check both candidate payloads per
story and group membership again in the analysis. Do not infer absence
of approximate duplicates or other exposure.

Use only 80 generated Fresh88 stories in 39 groups for the prior. For
each of six reader dimensions average reader means within each prompt,
then average the prompt means equally. No target-side fitting. On each
Fresh96 pair, compare this constant vector with fixed 3, original parent
and child20 outputs, and each prompt's scores centered as follows:

* Preserve the signed score difference on each dimension. Put the two
  scores symmetrically around the transferred dimension mean. Clip
  reported levels to [1,5], counting changed scores and any lost orders.
* As a negative control, exchange the two centered vectors. This tests
  whether attaching the higher value to the model's chosen story helps.
  This is a pair-dependent diagnostic, not a standalone rating. Do not
  average endpoints, estimate new weights or select a best shrinkage.

Report equal-prompt MAE and changes against the transferred constant,
raw predictions and exchanged assignment. Use exact fractional means.
Include endpoint counts, ties, ordering credit and cross-judge drift.
Use the same 4,000 paired prompt draws as fresh96_rank.py on all 16
pairs. Repeat on the 15 pairs with complete coverage across judges and
methods, resampling 15 prompts. Leave every pair out once. A necessary
screen for further testing is a negative upper 95% limit against the
constant and exchanged assignment on both judges, no ranking loss and
the same direction on complete pairs. Report both prompt versions
regardless. No new grades, runtime changes or promotion.
