# Sensitivity to sampled expert ballots

On an already analyzed TTCW development subset, 28 stories form 22 within-plot pairs across ten plots with at least one pair. Each story has three saved YES/NO ballot slots for each of 14 criteria. We hypothetically select one slot independently for each story and criterion and compute the resulting pair-order distribution exactly. This is an artificial sampling model; the slots are not authenticated as consistent individual experts.

Averaged across the 22 pairs, the sampled reference has the same direction as the original 42-ballot mean with probability **0.7845**, the opposite direction with probability **0.0964**, and a tie with probability **0.1192**. The original reference has no ties on these pairs. These are averages of conditional probabilities, not counts of newly observed expert decisions.

Against the sampled reference, equal-plot expected pair credit is **0.7799 for saved HBQ**, **0.6407 for saved TTCW14**, and **0.7789 for raw type/token ratio**. Credit is one for matching a strict direction, zero for the opposite direction, and one half if either prediction or sampled reference ties. Predictions are held fixed. These values use equal weight per plot, whereas the separately reported original-reference credits in `result.json` pool pairs; do not compare those columns as if weighting were identical.

This is a post-result sensitivity on a selected, dependent development cohort. Sampling slots independently across criteria and stories is not leave-one-expert-out, a human ceiling, a confidence interval, or evidence of population superiority. It does not establish which ballot or model judgment is correct, authenticate historical model provenance, supply new human labels, or justify a rubric change. Raw type/token ratio is a length-sensitive control.

`ballot_distribution.py` computes the exact integer-convolution distribution. `analyze.py --help` lists the separately retained private ballot, feature, prior-plan, sampling-plan and parser inputs needed to reproduce `result.json`; their hashes are bound in the output. The public package contains aggregate results only, with no stories or individual ballots.
