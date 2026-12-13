# Reader agreement on the stopped Arabic poetry prefix

The [stopped pilot report](../hbq-arabic-poetry-stopped-prefix-v1/README.md) compares CWR and a direct aesthetic comparator with each source-labeled reader separately. This companion result asks how the two existing readers ordered the **same ten completed poems**. It uses two of the five planned prompt groups, with five source systems per completed group. The other 15 of 25 planned cases remain incomplete after the run stopped, and the incomplete request remains held.

For each prompt, compare each pair of poems using each reader's existing numerical rating. These are derived within-reader orderings, not direct pairwise preference ballots. There are 20 completed within-prompt pairs and 30 further planned pairs involving incomplete cases on each axis.

| Source rating axis | Both readers strict, same direction | Both strict, opposite | Only one reader tied | Both tied | Same direction among pairs where both strict |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overall | 17 | 1 | 1 | 1 | 17/18 (94.4%) |
| Quality | 14 | 0 | 3 | 3 | 14/14 (100%) |

The reader-specific strict-pair denominators reproduce the earlier matched analysis: 19 and 18 for overall, 16 and 15 for quality. The conditional inter-reader denominators above are different, so these percentages cannot be compared directly with the method credits in the companion report as a human ceiling. Cases and pairs share prompts, systems and readers; the selected, sequential stopped prefix is small and nonrandom. Source reader labels are not independent identity authentication, and the actual original reader presentation is not independently verified. This is descriptive agreement, not general human reliability, accuracy or validation of either judge.

## Reproduction

`stopped_prefix_reader_agreement_v1.py --root <private-pilot-root> --output <new-output.json>` checks the exact plan, held record, prior V6 aggregate, reader CSV hashes and saved score, verdict and comparator-admission hashes from completed-case records. It joins the selected source keys, calculates the five pairwise dispositions per axis, and checks each reader's strict-pair denominator against the prior analysis. CSV rows are decoded locally; only aggregated counts are emitted. The two saved reader files and completed-case records remain private inputs. The hash bindings are not independent proof of provider execution, original reader identity or physical presentation.

Plan SHA-256 `093a9d99febbdf334b7c6c9e06866458dd2d195eb7006a3483cd54cb17a3f9c1`; held record `6e7231b371d64b627fc05bbd0339f24a7567f122c24d4b6d7ffee92501446bf3`; prior analysis `54ad8f69899620ea51621a70a2bffb873177a6c1779ad718690912b128c20d8c`; aggregate `b030dce5436f1bb5a9bbca6ae005b28525fe5714b6ca526d5a94ae1df8513d48`. No new human labels, model calls or request retries were made.
