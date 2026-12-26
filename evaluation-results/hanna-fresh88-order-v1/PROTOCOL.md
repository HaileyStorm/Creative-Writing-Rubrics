# Fresh88: did lower error translate into better story order?

Retrospective check after seeing both historical endpoints' published
prompt-group errors and inspecting file structure. Reuse the 19-item
[v5 schedule](../hbq-human-alignment-optimizer-v5-f20-confirmation-freeze-v1/README.md)
and its baseline and descendant 13 only. No new judgments. This is not
a new unexposed test. No access to other reference partitions.

Verify the pinned schedule, collector, saved answers, terminal recovery
and all 32 published group MAEs before interpreting rankings. Treat
the original Grok and Sol analyses as separate historical measurements.
Use every saved numeric score for replication. Separately restrict both
methods and both endpoints to the intersection of fully covered stories.
Report missingness, endpoints on the recorded 0–5 scale and tie counts.

Within each prompt compare each two stories on each of six dimensions
against the corresponding human means. Give half credit for a model
tie, exclude and count reference ties. Average strict dimension-pair
credits within each prompt then weight eligible prompts equally.
Report secondary order of six-dimension means. Compare a constant
(ties throughout). Score MAE across dimensions then items then prompts.
Use paired prompt bootstrap ranges (10,000 draws, seed 20261226) for
levels and changes and omit one eligible prompt at a time. No pooling
or repeat-grade claim. Agreement between endpoints is not repetition
by one judge. Report same strict order, reversal, single/double ties,
both right/wrong and drift. No candidate selection or promotion.
