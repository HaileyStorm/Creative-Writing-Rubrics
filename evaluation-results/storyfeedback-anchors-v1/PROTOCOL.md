# Is specific advice also correct?

Use [Rashkin, Clark, Huot and Lapata (ACL 2025)](https://aclanthology.org/2025.acl-long.1254/)
and the authors' [StoryFeedback release](https://github.com/google-deepmind/igen/tree/c4a89ac6d8803df461be3a306868604b340dfb96).
Retain the original attribution and CC BY 4.0 terms for non-code
materials. Publish only aggregates. No new grading, source redistribution
or human ratings. This is separate from the prepared CWR combined run.

Use [design.py](design.py) with the original data.zip and the plan from
[the earlier study](../storyfeedback-specificity-baselines-v1/README.md).
Exclude its 21 seed stories and public example 209. Require the same
seed, noise, exact input story, prompt and shot setting, and different
generating model labels. Include tied and identical feedback. Of 115
eligible seeds (148 pairs), sort by hash as coded and take alternating
seeds starting with the first. Normalized input and gold story tokens
are disjoint across seeds. This leaves 58 development seeds, 79 pairs,
140 feedback IDs. Code parsed ratings for structure, without consulting
their values for this design. Prior exposure is possible. No scoring
or analysis of the remaining 57 seeds / 69 pairs.

Count distinct words shared with the presented story that occur in at
most two development seed vocabularies. A seed vocabulary unions the
input versions with eligible pairs. No gold text in predictions.
Compare with unrestricted distinct overlap, fraction of unique feedback
trigrams found in the input, feedback token count and constant.
Case-folded ASCII alphanumerics. Require common support; exclude either
feedback shorter than three tokens. Prediction SHA-256:
`a6b74ceeb7555ff4fc339fb1d14d049767f846a214ab909540fe95309ff7ffb0`.

Primary: human specificity. Secondary: correctness and error detection.
Report missing and tied aggregates separately, score endpoints and pair
counts. Give half credit for prediction ties on strict human pairs.
Average within seed then equally across informative seeds. Compute
paired 95% percentile ranges over 10,000 seed resamples (seed 1254).
Also show all three outcomes on their common strict intersection and
report how often a more specific suggestion scored lower on correctness
or detection. No individual rater or repeat-judge claim.

Only consider broader specificity testing if at least 20 seeds contribute,
anchor credit reaches .65 and the paired lower limits against length,
trigram and unrestricted overlap are positive. No automatic replication,
CWR promotion or inference about actual revision benefit.
