# Fixed binary controls

A small, standalone, standard-library API for comparing aligned binary judgments against fixed all-YES and all-NO predictions. It performs arithmetic only: no files, datasets, reference loading, provider calls, fitting, threshold selection or uncertainty estimation.

This source-only package contains no study data, observed study result, private source locator, credential or user identifier. Invented checks exercise the API contract; they do not establish real-study admission, current-model validation, human correctness or a quality improvement.

## API

The module lives in evaluation-results/binary-fixed-controls-v1. It is provided as source alongside this README; it is not an installed hbqrs API and is not included in the HBQ-RS wheel. Import it while working in this directory, or add this directory to Python's import path. For example, from a repository-root Python session:

    import sys
    sys.path.insert(0, "evaluation-results/binary-fixed-controls-v1")
    from binary_controls import compare_binary, json_compatible

    report = compare_binary(
        [True, True, False, None],
        [True, False, False, True],
        groups=["first", "first", "second", "second"],
    )

True means the positive class (YES), False the negative class (NO), and None unavailable. Each label must be an actual bool or None; integers, strings, scores and automatic coercion are rejected. Callers must choose and document any mapping from their source states before using this API.

Reference and prediction iterables must have equal lengths. A cell is assessed only when both entries are bool. Both fixed controls are evaluated on that identical intersection. A present reference paired with an unavailable prediction does not enlarge either control's denominator. Missingness is partitioned into reference-only, prediction-only and both missing; planned and assessed counts remain explicit. Missing cells are never negative predictions or observed errors.

Optional group labels must be strings with one entry per cell. Reports retain every supplied group, including groups whose cells are entirely unavailable. Output group ordinals follow first appearance; input labels are not returned. The pooled report is cell-weighted. No macro-average, group weighting, group selection or dataset pooling rule is imposed.

Inputs are consumed once into tuples to validate alignment and are not modified. Iterators therefore work, but should be finite. The function returns aggregate dictionaries, not individual cells.

## Returned quantities

For the model and each fixed control, confusion counts use the same convention:

| Human/reference | Predicted YES | Predicted NO |
|---|---|---|
| YES | true positive | false negative |
| NO | false positive | true negative |

Accuracy is (TP+TN)/N; sensitivity is TP/(TP+FN); specificity is TN/(TN+FP). Balanced accuracy is their mean only when both reference classes occur. A missing denominator yields None, including all accuracy values when no cell is assessed. Empty planned coverage is undefined rather than zero.

The report includes both fixed controls and the model-minus-control accuracy differences on those same cells. All-YES predicts positive for every assessed cell; all-NO predicts negative. Neither control is selected or learned from class frequencies. Both are reported without choosing the better result.

Rates and differences are exact fractions.Fraction objects; zero and negative values are preserved. Use json_compatible(report) to convert them to numerator/denominator objects, with undefined quantities remaining None (JSON null):

    import json
    text = json.dumps(json_compatible(report), allow_nan=False)

The utility does not fit a per-group majority-class predictor. Class prevalence still affects ordinary accuracy; sensitivity, specificity and balanced accuracy expose different aspects of the same counts. A balanced-accuracy convention using only an observed class is deliberately not substituted for the undefined two-class quantity.

## Meaningful invented checks

From the repository root, run:

    python -B evaluation-results/binary-fixed-controls-v1/test_invented.py

The checks cover an imbalanced example with all four confusion cells and signed differences against both constants; all three missingness categories; per-group reconciliation and retention of an unavailable group; class-label reversal; absent-class and empty denominators; exact JSON conversion; and rejection of misaligned or nonbinary inputs. They read no research inputs and make no provider calls.

## Interpretation

A cell is a counting unit, not an independence claim. Repeated judgments, shared examples, raters, criteria and groups may be dependent. This API supplies no confidence interval, p-value, causal conclusion, human reliability ceiling, superiority decision or promotion rule. A reference label's validity and the original prediction's admission/provenance remain the caller's responsibility.

The fixed controls help interpret binary agreement under class imbalance. They are not literary judges or substitutes for form-appropriate strong comparators. No current rubric/model behavior or real dataset is validated by this code-only package.
