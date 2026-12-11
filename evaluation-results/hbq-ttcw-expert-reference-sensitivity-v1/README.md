# TTCW expert-reference sensitivity

This retrospective development analysis describes disagreement in previously opened expert ballots and how two deterministic changes to the reference affect an existing matched comparison. It introduces no new ratings or model evaluations. The 28 stories in the matched comparison are a subset of the 36 in the agreement analysis; these are not independent replications.

## Agreement in the saved ballots

The saved data contain 36 stories, 14 criteria per story, and three binary ballot slots per criterion: 504 cells and 1,512 ballots. The counts of cells with zero, one, two, or three YES ballots are 262, 167, 57, and 18 respectively. Thus 280 cells are unanimous and 224 are split. Agreement over all three unordered slot pairs per cell is 70.37%. The YES prevalence is 335/1,512; the pooled prevalence-adjusted, Fleiss-style kappa is 0.141.

The identities of the ballot slots are not established across criteria or stories. Pooling also combines criteria with different prevalences. These descriptive quantities are not an estimate of a human ceiling or of agreement in a broader population.

## Sensitivity of the matched comparison

The existing matched development comparison contains 28 stories across 12 plots, forming 22 within-plot pairs. Its original expert-reference ordering has no ties. The existing HBQ and TTCW14 scores receive 20 and 15.5 direction credits respectively out of 22, counting a score tie as half a credit.

| Reference perturbation | Pairs whose reference order stays separated | Pairs whose possible ranges overlap or touch | HBQ / TTCW14 credits in separated pairs | HBQ / TTCW14 credits in unresolved pairs |
| --- | ---: | ---: | ---: | ---: |
| Remove any one ballot per story | 21 | 1 | 19 / 14.5 | 1 / 1 |
| Remove one ballot independently per criterion per story | 5 | 17 | 5 / 4.5 | 15 / 11 |

The ranges are conservative per-pair envelopes, not confidence intervals; their extreme values need not be jointly attainable across all pairs. The second calculation can remove a different slot for each criterion, so it is not a leave-one-expert-out analysis. Pairs share stories and plots. These results do not establish the correctness of a reference, a causal explanation, model superiority, or prospective validation.

This supplements the earlier [expert-reference analysis](../hbq-human-alignment-ttcw-expert-v1/). Original source and model provenance remain those of the existing development data; no new provider or native-execution verification is claimed.

## Reproduction

`summary.json` contains aggregate counts and credits only. `project.py` checks the exact hashes and accounting of two retained local aggregate files, then projects their public summary:

```text
python -I -B project.py --agreement <agreement-aggregate-v1.json> --sensitivity <pair-sensitivity-v1.json> --output <new-summary.json>
```

The input aggregates are not distributed here. The script reproduces the projection from those aggregates; it does not independently replay or authenticate the original ballots or model results. Individual ballots, story identifiers, and story text are not included.
