# Premise-held-out calibration of saved CWR scores

This exploratory analysis uses 51 previously scored PsychDepth development stories in ten premises. For each story, the reference is the mean of five existing readers' five 1–5 quality ratings. The CWR scores are saved full-rubric results. To evaluate a simple monotone mapping, each premise is held out while a nonnegative affine mapping from CWR's 0–100 score to the reader scale is fitted by weighted least squares on the remaining premises; each training premise receives equal weight. Predictions are clipped to 1–5. The training-reference mean, also weighted equally by premise, is the constant comparator.

| Prediction | Equal-premise MAE | Equal-premise MSE |
| --- | ---: | ---: |
| Held-out fitted mapping | 0.5347 | 0.3961 |
| Held-out training mean | 0.5223 | 0.3741 |
| Fixed 1 + CWR / 25 | 0.5317 | 0.4268 |
| Fixed value 3 | 0.5235 | 0.3700 |

The fitted mapping has lower mean absolute error than the training mean on four premises, equal error on one, and higher error on five. The fit minimizes squared error on its training groups; both error measures above describe held-out groups. One of ten fitted slopes is zero. Among 110 within-premise comparisons derived from reader means, the fitted mapping earns 58.5 credits with six prediction ties; the fixed linear mapping earns 61.5 with no prediction ties. Each constant earns 55 with 110 ties. A human or prediction tie contributes half credit. These are comparisons derived from scalar ratings, not direct human pairwise votes.

None of the 51 saved CWR scores is at 0 or 100, within one point of those endpoints, or outside that range. None of the held-out fitted values is at 1 or 5, or within one point of those endpoints on the 1–5 scale. These endpoint counts concern this selected panel and thresholds; they do not establish that either scale is generally free of compression or saturation.

The panel, model outputs and analytical question are previously explored. The same readers and potentially other dependencies cross premise folds; missing cases and prior source/encoding limitations remain. This does not establish independent generalization, a validated calibration, causal improvement, or a reason to change the canonical scorer. It also does not authenticate the original provider or native execution.

`summary.json` contains aggregate results only. `project.py` checks and copies a pinned retained aggregate and reconciles the accounting. `calibrate.py` performs the underlying group-held-out calculation on a caller-provided panel and was checked against the retained 51-case inputs: its aggregate errors, fold outcomes and pair counts match this report. Individual reference values and predictions are not distributed. Neither script authenticates the saved model calls or establishes that the chosen groups are independent.

For a new analysis, supply a JSON object with a `rows` array. Each row contains a unique string `id`, a string `group`, a `score` between 0 and 100, and a `target` in the declared reference range. Numbers can be JSON numbers or exact fraction strings. For example, `{"rows": [{"id": "example-1", "group": "prompt-A", "score": 62, "target": "7/2"}]}` illustrates one row; analysis requires at least two groups. Run:

```text
python -I -B calibrate.py --input <private-panel.json> --output <new-aggregate.json> --target-min 1 --target-max 5
```

The tool writes aggregate data to a new file and does not publish its input. For a different reference range, set the target bounds explicitly. Its fixed linear comparator maps 0–100 to that range, and its fixed constant is the range midpoint. Choose groups and reference exposure appropriate to the intended analysis; passing the input checks does not establish validity, independence, privacy, or permission to use the data.
