# Long-form agreement with retained one-sided judgments

Two saved passes over one novella agree on 132 of 139 matched criterion
states, with four-state Cohen's kappa **0.8272**. Of 155 planned pairs,
16 lack a qualified observation on one side. The previously published
[missingness analysis](../hbq-longform-kappa-missingness-v1/README.md) allowed
both sides of those 16 pairs to vary and obtained a relaxed kappa range of
0.5621–0.8922.

The retained records contain one side for each missing pair. The earlier-only
packet has seven YES and one NO; the later-only packet has eight YES. Fixing
those 16 known states and allowing their missing counterparts to take any of
the four states gives an exact completion range of **0.5628–0.8359**.
Exact endpoints are 4589/8154 and 5527/6612. The range is narrower, especially
at its upper end, but remains sensitive to unobserved outcomes.

The earlier-only packet was originally rejected and is included solely as its
previously qualified CRLF-policy projected descendant. Its original rejection
remains unchanged. The opposite later packet remains unadmitted; likewise the
earlier packet opposite the later-only observations remains rejected. No
missing verdict is imputed or newly admitted.

This is a descriptive sensitivity calculation over one selected work and
historical model records. The two passes used different runtime and transport
arrangements, and the saved qualification was not independently replayed as
native execution. The range is not a confidence interval, controlled
repeatability estimate, human alignment result, whole-work score, or evidence
that each mathematically possible completion would be semantically admissible.
No new model call, human label or rubric promotion follows.

## Reproduce the calculation

`analyze.py` reads the existing public transition table, verifies its hash, and
enumerates the 165 possible four-state margins for each set of eight unknown
counterparts. For each of the 27,225 margin combinations, attainable minimum
and maximum agreement are computed separately for the two packets. Kappa
extrema are compared as exact fractions. An independent, separately structured
enumeration reproduced both endpoints.

```text
python analyze.py --matched ../hbq-sol-longform-saved-state-contrast-20261029/report.json
```

The matched transition table is public. The one-sided state counts above were
projected from hash-bound local retained records; the private records are not
published, so the public calculation alone does not establish their provenance
or authenticate native execution. This report includes no text, individual
verdicts, or human ratings.
