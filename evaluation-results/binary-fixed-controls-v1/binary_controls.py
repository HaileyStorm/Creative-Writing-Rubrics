"""Pure same-cell binary comparisons against fixed all-YES and all-NO controls.

True is the positive class; False is negative; None denotes unavailable.
No file, provider, reference-loading, fitting or inference operations.
"""
from fractions import Fraction

__all__ = ["compare_binary", "json_compatible"]


def _rate(numerator, denominator):
    return Fraction(numerator, denominator) if denominator else None


def _metrics(tp, fn, fp, tn):
    positive, negative = tp + fn, tn + fp
    sensitivity = _rate(tp, positive)
    specificity = _rate(tn, negative)
    return {
        "confusion": {
            "true_positive": tp, "false_negative": fn,
            "false_positive": fp, "true_negative": tn,
        },
        "assessed": positive + negative,
        "reference_positive": positive,
        "reference_negative": negative,
        "accuracy": _rate(tp + tn, positive + negative),
        "sensitivity": sensitivity,
        "specificity": specificity,
        "balanced_accuracy": (sensitivity + specificity) / 2
        if sensitivity is not None and specificity is not None else None,
    }


def _counts():
    return dict.fromkeys((
        "planned", "missing_reference_only", "missing_prediction_only", "missing_both",
        "true_positive", "false_negative", "false_positive", "true_negative",
    ), 0)


def _add(counts, reference, prediction):
    counts["planned"] += 1
    if reference is None or prediction is None:
        key = ("missing_both" if reference is prediction is None else
               "missing_reference_only" if reference is None else "missing_prediction_only")
        counts[key] += 1
        return
    key = ("true_positive" if prediction else "false_negative") if reference else (
        "false_positive" if prediction else "true_negative")
    counts[key] += 1


def _summarize(counts):
    model = _metrics(*(counts[k] for k in (
        "true_positive", "false_negative", "false_positive", "true_negative")))
    positive, negative = model["reference_positive"], model["reference_negative"]
    controls = {
        "all_yes": _metrics(positive, 0, negative, 0),
        "all_no": _metrics(0, positive, 0, negative),
    }
    missing = {k: counts[k] for k in (
        "missing_reference_only", "missing_prediction_only", "missing_both")}
    assessed = model["assessed"]
    return {
        "coverage": {
            "planned": counts["planned"], "assessed": assessed,
            "unavailable": sum(missing.values()), **missing,
            "assessed_fraction": _rate(assessed, counts["planned"]),
        },
        "model": model,
        "fixed_controls": controls,
        "model_minus_control_accuracy": {
            name: model["accuracy"] - control["accuracy"] if assessed else None
            for name, control in controls.items()
        },
    }


def compare_binary(references, predictions, *, groups=None):
    """Compare aligned bool/None iterables; optionally report each string group.

    A cell is assessed only when both entries are actual bool objects.
    Both fixed controls use that exact intersection. No coercion, weighting,
    best-control selection, macro-average or uncertainty estimate is performed.

    Group reports retain all supplied groups, including wholly unavailable ones.
    Ordinals follow first appearance; the input group labels are not returned.
    The pooled report weights cells, not groups. Inputs are never modified.
    """
    if isinstance(references, (str, bytes)) or isinstance(predictions, (str, bytes)):
        raise TypeError("Reference and prediction inputs must be label iterables")
    refs, preds = tuple(references), tuple(predictions)
    if len(refs) != len(preds):
        raise ValueError("Reference/prediction lengths differ")
    for values in (refs, preds):
        for value in values:
            if value is not None and type(value) is not bool:
                raise TypeError("Each label must be bool or None; coercion is not supported")
    labels = None
    if groups is not None:
        if isinstance(groups, (str, bytes)):
            raise TypeError("Groups must be an iterable of string labels")
        labels = tuple(groups)
        if len(labels) != len(refs):
            raise ValueError("Group/cell lengths differ")
        if any(type(label) is not str for label in labels):
            raise TypeError("Each group label must be a string")
    pooled, grouped = _counts(), {}
    for index, (reference, prediction) in enumerate(zip(refs, preds)):
        _add(pooled, reference, prediction)
        if labels is not None:
            if labels[index] not in grouped:
                grouped[labels[index]] = _counts()
            _add(grouped[labels[index]], reference, prediction)
    return {
        "schema_version": 1,
        "comparison": "same_cell_fixed_binary_controls",
        "pooled": _summarize(pooled),
        "groups": None if labels is None else [
            {"ordinal": ordinal, **_summarize(counts)}
            for ordinal, counts in enumerate(grouped.values(), 1)
        ],
    }


def json_compatible(value):
    """Convert this API's Fractions to exact rational objects, without I/O."""
    if isinstance(value, Fraction):
        return {"numerator": value.numerator, "denominator": value.denominator}
    if isinstance(value, dict):
        return {key: json_compatible(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_compatible(item) for item in value]
    return value
