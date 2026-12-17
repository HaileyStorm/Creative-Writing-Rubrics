# Synthetic state-tracking robustness diagnostic

An explicit focal-state evaluator identified all **six clear cases** correctly and abstained on **one of two uncertain cases**. The second uncertain case remains held, so the planned eight-case screen is incomplete. This is a factual probe, not a test of literary quality or human alignment.

| Measure | Result |
| --- | --- |
| Clear cases: correct / wrong / abstained / missing | 6 / 0 / 0 / 0 |
| Uncertain cases: abstained / asserted / missing | 1 / 0 / 1 |
| Three changing vs stable pairs: explicit state count higher / tied / lower | 3 / 0 / 0 |
| Same pairs: seven-question CWR score higher / tied / lower | 0 / 3 / 0 |
| Same pairs: experimental confidence projection higher / tied / lower | 1 / 1 / 1 |
| Same pairs: word count higher / tied / lower | 0 / 0 / 3 |

Eight short passages were authored for this diagnostic. Before judging, an independent agent assessed the anonymized factual conditions and agreed with the intended six clear and two uncertain classifications. One uncertain passage involved conflicting testimony; another had missing observations. This review is not a human reference or proof of model independence. The focal state was supplied to the evaluator. Both methods used Sol/high; the candidate counted zero, one, or two-or-more persistent changes, and the CWR comparison used seven comprehensibility questions. Exact-quotation checks establish that submitted evidence occurs in the passage, not that it supports the answer.

The original run stopped after two completed cases. On case three, the evaluator abstained and included three valid exact quotations, while the runner required an empty evidence list for abstention even though the response schema permitted quotations. That response remains rejected and held. After the stop, the instructions and validation were amended to allow zero to three quotations with an abstention, and only the five cases the original process had not reached were run under a separate contract. The table combines the original completed prefix with that amended continuation. It is **not** an unchanged, prospectively completed eight-case study, and the held response is not counted as an admitted result.

The passages are small and constructed, with lexical and length shortcuts; state change is not inherently better writing. The counts therefore do not establish general state-tracking performance, quality, calibration, human agreement, or grounds to promote a rubric. They motivate a more realistic, independently evaluated test. See the [earlier three-pair diagnostic](../hbq-state-change-diagnostic-20261217/README.md) for a separate small test. The [aggregate](aggregate.json) and [analysis source](analyze.py) are public; regeneration requires the retained private predictions and stimuli under their recorded hashes. No passages, quotations or individual model outputs are published.
