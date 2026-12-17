# Matched playability comparison across two Ludic cohorts

Across 62 of 72 selected game-character backstories, direct playability grading
agreed with the ordering of expert mean ratings more often than the existing
nine-question character-sheet rubric. This is a post-hoc combination of two
previously reported studies, not a new experiment or evidence of general
literary quality. All four methods below use the same available cases and
1,781 pairs whose expert means differ; a predicted tie receives half credit.

| Method | Agree | Tie | Oppose | Pair credit |
| --- | ---: | ---: | ---: | ---: |
| Nine-question CWR | 530 | 661 | 590 | .4832 |
| Direct playability | 1,007 | 503 | 271 | .7066 |
| Author's playability index | 1,068 | 133 | 580 | .6370 |
| Word count | 950 | 7 | 824 | .5354 |

There were 110 expert-mean ties among the 1,891 possible pairs. The first
study contributes 33/36 cases and the second 29/36; five second-study cases
had insufficient eligible expert ratings and two model-incomplete cases had
references deliberately unopened. Three first-study cases lacked eligible
references. A held candidate response remains held and was not retried. Both
studies used current-account Sol/high for CWR and direct grading; the author
index is supplied by the dataset, not independently rerun. The previously
tested confidence and choice-and-hook candidates are not included here:
they were not both available on all matched cases. Their separate results
remain in the original reports.

Among 338 strict pairs from the same story generator, CWR/direct/index/length
credits were .3994/.5814/.5592/.5178. Different-generator pairs had credits
.5028/.7360/.6552/.5395 over 1,443 strict pairs. Within-study and cross-study
pairs are also separated in the aggregate: these groups overlap the generator
partitions and must not be added as independent datasets. The combined sample
has only four distinct CWR scores and four distinct direct scores. On the
62 matched cases, CWR had 16 exact ceiling scores and direct had nine; neither
had an exact floor score. These are also their inclusive 10%-near-boundary
counts. The index had no exact or near-boundary scores; word count has no
formal bounds.

A 2,000-draw paired story bootstrap stratified by study and generator gives a
conditional 95% interval for direct-minus-CWR credit of [.1371, .3077] pooled
and [.0765, .2811] within generator. It resamples stories, holds the observed
expert means fixed and does not resample experts. The source selection and
shared experts, repeated story pairs, one game setting, prior exposure and
possible differences between the two judging runs constrain the inference.
Direct playability and the character-sheet rubric ask different questions;
their difference can reflect construct mismatch as well as discrimination.
These results do not establish a causal explanation, calibration, independent
confirmation, revision utility or a promoted replacement.

The original studies are [the initial comparison](../ludic-playability-20261216/)
and [the table-entry follow-up](../hbq-ludic-table-entry-20261216/). This
analysis verifies the two input hashes and recomputes both original within-study
pair partitions before combining them. Exact story hashes and IDs are disjoint
across the selected cohorts. Private predictions and expert-reference
projections remain local; the public artifact contains aggregate counts only.
No new provider call or reference rating was collected for this analysis.

`analyze.py RESEARCH_ROOT OUTPUT_JSON` regenerates `aggregate.json` when the
previously retained, hash-pinned private inputs are available beneath
`RESEARCH_ROOT`. It opens the already-retained source archive's story metadata
member to identify generator and cell; it does not open its rating member.
The script creates its output exclusively and does not overwrite evidence.

A separate [individual-expert sensitivity](../ludic-expert-reliability-20261217/)
compares the same saved predictions with individual expert orderings and an
other-expert benchmark, with dependence and peer-support limitations.
