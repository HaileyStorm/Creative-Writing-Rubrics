# When the reference changes, does the same reader switch?

Post-result development extension of [cadence](CADENCE.md) on the
same previously inspected corpus 3 files. Freeze after checking
reference reuse and overlap of worker IDs, before computing shared
choice transitions. No new source, reader, model call or fitted rule.

Use unordered candidate pairs matched by exact text. Pair distinct
reference excerpts for those candidates. Exclude five comparisons
with identical reference and exchanged positions. Keep separate the
435 comparisons at fixed candidate order and 448 with positions
exchanged. Join only records with the same nonblank worker key on
both triplets. These are not repeats of an identical task. Never
emit keys, texts or individual choices.

Decode to candidate identity. Primary: among fixed-order shared-reader
slots where the reader chose different candidates, count the share
where each method also switched in the right direction. Opposite
switches count as errors. Report all ties and non-switches and net
(right switch minus opposite switch) / all reader switches. Also
report switches when readers stayed, ordinary credit on both choices
(half for a prediction tie), and the same measures for swapped order.
Do not reward always choosing one position as successful adaptation.

Use the [same fixed rules](cadence.py), including word-set Jaccard,
trigrams, closest length, punctuation and word-run distributions and
position controls. Weight shared-reader slots equally, show a sensitivity
giving each candidate pair equal weight among pairs with reader switches,
and recompute pooled net omitting each excerpt wherever it occurs.
Report the paired net difference of cadence versus character trigrams.
Overlapping triplets, readers and books preclude independent-trial
inference. A positive omission range does not certify generalization.
No promotion, voice-preservation or revision-benefit claim.
