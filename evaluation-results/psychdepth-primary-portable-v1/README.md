# Portable fixed-panel directional comparison

This standard-library program computes the primary within-premise comparison and missing-data bounds for a 61-story, ten-premise, five-reader panel. It was written for a study using the [PsychDepth source](https://github.com/PlusLabNLP/psychdepth) and the [associated paper](https://aclanthology.org/2024.emnlp-main.953/). It ships no source stories, reader ratings, model outputs, credentials or study results.

## Input

Supply JSON on standard input with one top-level `stories` array. Each of the 61 objects has exactly these fields:

```json
{
  "id": "example-story-id",
  "premise": "0",
  "cwr": "74.25",
  "pds": "3.4",
  "readers": [[1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [1, 2, 3, 4, 5]]
}
```

This single invented object illustrates the shape; it is not a complete input. IDs must be unique strings. Premise IDs `0, 2, 3, 4, 5, 6, 7, 8, 11, 12` must contain respectively `6, 7, 6, 5, 7, 6, 6, 7, 5, 6` stories. The five reader vectors must be in the same reader order for every story. Each vector contains five integer quality ratings from 1 to 5; use `null` for an unavailable cell. Each model score is an exact decimal or rational string, integer, or `null`: CWR uses 0–100 and PDS uses 1–5. Do not supply floating-point JSON numbers because exact ordering and ties matter.

For example, on Windows PowerShell:

```powershell
Get-Content -Raw private-panel.json | python portable_primary.py
```

Keep the input file appropriately private. The program does not authenticate the input source, verify a reader-order mapping, reconstruct score receipts or authorize release of the input. Those are caller responsibilities.

## Calculation and output

A reader composite is the mean of that reader's five ratings only when all five are available. For every unordered pair within each premise, an arm receives 1 if its score order agrees with the reader-composite order, 0 if it disagrees, and 1/2 if either order is tied. The primary contrast is PDS credit minus CWR credit, averaged within each premise and then equally over ten premises.

The output includes the full-panel point only when all 790 planned pair-reader slots have both credits; otherwise it is `null`. It separately reports the conditional equal-premise difference among slots where both credits are known, the number of represented premises, and conservative full-panel completion bounds. Per-arm bounds and known counts retain each arm's own missingness. The bounds treat unknown credits as ranging from 0 to 1; they are not confidence intervals and need not be jointly sharp. Exact results are JSON numerator/denominator objects.

The five readers and ten premises recur across comparisons, so pair-reader slots are not independent observations. This arithmetic does not establish model quality, statistical significance, provider authenticity, human-expert validation or release readiness. A complete report should disclose selection, missingness, source rights, input context and any differences between evaluator contracts.
