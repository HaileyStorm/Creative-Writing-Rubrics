# Does a proportional deduction recover useful distinctions?

Freeze this retrospective test after the historical full-score results,
inspection of example zero scores and the earlier [small repeat study](../hbq-multisample-human-direction-v1/README.md).
Use only the same 80 generated stories; no other cohort or calls.
Pin the 160 score files by SHA-256 of concatenated binary SHA-256
digests in sorted item ID order, Grok then Sol:
`a12006a933057c7e98a0c7c9f88456b160fd79004ecdad9e1f44879596a1ca9e`.
Check each final score against the paired projection and reconstruct
the observed score within printed rounding tolerance. Retain provisional
scores for reproduction and separately exclude any story provisional
on either judge. Never replace an admitted score.

Use four stages: recorded base B, unclipped B − D, recorded final, and
the candidate B × (1 − D/100), where D is the recorded point deduction.
The three module caps total 18. A point deduction becomes a percentage
of the earned base: the same at B=100, smaller below it. No weight search.
Use exact printed decimals. Count positive bases at zero final and
how many still allow a positive upper bound. Separate strict corrections,
new errors and ties from the effect of clipping.

Repeat [the same reader comparison](JUDGES.md) on each stage. Primary:
candidate minus final reader credit, equal prompt weight with the same
10,000 paired prompt resamples. Compare against base too. Report cross-
judge strict stability, reversals, ties, shared correct and wrong counts
and net. Consider further testing only with lower limits above zero
against final on both judges, positive gains on the nonprovisional
subset and higher equal-prompt net joint credit. No runtime change.
