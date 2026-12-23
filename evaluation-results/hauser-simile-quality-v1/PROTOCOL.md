# HAUSER: can the metrics select a better simile for the same sentence?

Use the authors' [150-row release](https://github.com/Abbey4799/HAUSER/blob/5c197c5a0127dabdd7938028aaa1c699ba7c6a9a/data/human_annotated.csv)
at SHA-256 `9f48b011352d3832cd9ad1779df30790d804f02de39ea7a9a8b99f2f7e283ea5`.
These are generated English candidates, not human-authored poems.
The [paper](https://aclanthology.org/2023.acl-long.702/) describes
selection after removing difficult or disputed examples. The source
and published summaries are exposed. The CSV has been decoded to
inspect structure, not to interpret the ratings. No claim of unseen
or unfiltered material.

Group by exact literal sentence; omit two singletons. Within group
sizes 2, 3, 4, 5 sort ascending by SHA-256 of UTF-8
`cwr-hauser-within-source-v1`, a null byte and the exact UTF-8 literal.
Take the first 4, 7, 6, 4 groups respectively. Development: 21 sources,
73 candidates, 101 unordered pairs. Index digest (nested lists of
zero-based data row positions, compact JSON, size then hash order):
`fe71b1a46c9b8151235eb63b493fcb6ee731b9ad74ee4d30228e287eaa584e79`.
Keep remaining 21 groups / 75 candidates / 106 pairs out of analysis.
Only use the three quality fields as human outcomes, not creativity
or informativeness. No new judgments or data transfers.

Primary: [published Quality formula](https://github.com/Abbey4799/HAUSER/blob/5c197c5a0127dabdd7938028aaa1c699ba7c6a9a/code/calculate_correlation.py#L11-L18)
(3 parts KB relevance, 2 MNLI consistency, 1 emotion consistency)
minus BERTS_large credit. Use released values with exact rational
comparisons. Also report each component, COMET relevance, BLEU2,
rouge2, meteor, negative perplexity, longer candidate by whitespace
words, casefolded Unicode word-set Jaccard against the literal and
constant. Do not fit or select a winner. Require finite inputs and
three integer 1–5 ratings, stop rather than silently reducing coverage.

Order by the mean of the three quality scores, omit tied reference
pairs, give one for correct, half for model ties, zero for reversal.
Average within source then equally over sources with strict pairs.
Report pooled counts, score ties, human endpoint and missing counts,
and paired 95% percentile ranges resampling eligible source groups
10,000 times (NumPy default RNG seed 5505). Secondary: repeat the
ordering comparison with each of three annotator columns separately,
holding groups fixed where eligible per column. This is reference
sensitivity, not independent judge repetition. No CWR score, direct
model rating, generalization claim or promotion from these data.
