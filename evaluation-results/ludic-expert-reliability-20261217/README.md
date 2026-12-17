# Individual-expert playability comparison

The two previously analyzed Ludic cohorts allow a comparison against individual
expert rankings, rather than only expert means. On the same 62 model-complete
backstories, 24 pseudonymous rater keys supplied 1,425 co-rated story-pair
slots. Individual raters tied 321 slots, leaving 1,104 strict slots across 545
distinct story pairs. Each method is compared with the *same* strict slots;
a predicted tie receives half credit. The equal-expert column first computes
credit for each rater key and then averages those credits. The pooled column
weights each strict slot equally.

| Prediction | Agree | Tie | Oppose | Equal-expert credit | Pooled credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nine-question CWR | 322 | 385 | 397 | .4436 | .4660 |
| Direct playability | 603 | 293 | 208 | .6252 | .6789 |
| Author's playability index | 613 | 72 | 419 | .5249 | .5879 |
| Word count | 563 | 7 | 534 | .5572 | .5131 |
| Other-expert mean | 708 | 50 | 346 | .6318 | .6639 |

For each held-out rater and each story, the other-expert comparator averages
all *other* ratings for that story. The sets of other experts can differ
between the two stories. Each comparison uses at least two other ratings per
story: 818 strict slots have two on the less-rated story, 173 have three, and
113 have fourteen. The pooled and equal-expert differences arise because
raters contributed different numbers of strict comparisons. Those peer
averages use more individual judgments than one model score and are **not a
human ceiling**.

As a sensitivity check, restricting the peer comparator to experts who rated
both stories excludes 133 strict slots. On the remaining 971 slots, equal-expert
credits for CWR/direct/index/words/peer are .4414/.6300/.5312/.5472/.6119.
The shared-peer comparator uses only one other expert in 279 of those slots;
its support varies and its mean is not directly equivalent to the first peer
comparator. All methods in this sensitivity use the same 971 slots.

A 4,000-draw bootstrap resampling held-out rater keys, with the 62 stories and
peer estimates fixed, gives a descriptive 95% interval for equal-expert
**direct minus CWR** of [.0789, .2803] on all strict slots and direct minus
other-expert mean of [−.0581, .0464]. The two estimates are dependent because
raters appear in each other's peer averages. Stories are shared, rater IDs are
pseudonymous, expert independence is unverified, and the sample was selected
from one game setting. This interval does not establish general equivalence
between direct grading and people, nor does a pair count imply independent
observations. Different prompts and contexts may also affect the model and
human judgments. These are post-hoc same-source development results, not
independent confirmation or general literary-quality validation.

The [pooled expert-mean comparison](../ludic-pooled-playability-20261217/)
reports the source, selection, missing cases, distinct study conditions and
score distributions. This analysis interprets only the same 62 previously
selected and projected expert outcomes; it verifies that all reconstructed
means and counts match the earlier projections. No new model call was made.
Raw stories, rater identifiers and individual ratings remain private. An
independent story-pair-first recount matched each pooled agree/tie/oppose
partition and denominator; it did not independently recompute the bootstrap.

To reproduce with the retained private source and frozen inputs, run
`analyze.py RESEARCH_ROOT OUTPUT_JSON`, followed by
`recount.py RESEARCH_ROOT OUTPUT_JSON`. The first command creates its output
exclusively; neither script publishes or prints individual ratings.
