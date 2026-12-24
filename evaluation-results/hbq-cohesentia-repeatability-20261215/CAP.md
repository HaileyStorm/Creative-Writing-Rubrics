# Should one passage count once?

Development only, after the shared-passage counts and earlier alignment
results were known. Use the same 12 selected CoheSentia stories, two
saved readings, seven coherence leaves, and trained-rater consensus.
Do not infer that identical citations necessarily represent one problem.

First reconstruct the original weighted YES / (YES + NO) score to its
printed precision. Hold applicability fixed. Within each story, reading
and verdict, split each assessed question's weight equally over its
distinct uniquely located artifact spans. For identical spans across
questions keep the largest contribution instead of the sum. A question
with no such span retains its full weight separately. Primary: cap NO
only. Secondary: cap both YES and NO, separately. No collapsing across
verdicts, partial overlaps, titles or ambiguous quotes. Retain every
original diagnostic. Use exact weights, round final scores to four
decimal points on 0–100 as in the saved score.

Compare credit on strict reference pairs (half for ties), stable right
minus stable wrong over those pairs, and repeatability over all 66
pairs, including ties, reversals, absolute score drift and endpoints.
Include unchanged canonical, confidence and direct readings. Use the
existing paired stratified story bootstrap (10,000 draws, seed 20261223)
with fixed reference scores. Advance only for further testing if the
NO cap gains at least .03 over canonical on both readings and net stable,
matches direct net, and does not increase mean absolute drift or flips
over canonical. No automatic promotion or new judgments.
