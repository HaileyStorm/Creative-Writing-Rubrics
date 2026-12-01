"""Invented Boolean examples only; no dataset, reference or provider access."""
import json
from fractions import Fraction
from binary_controls import compare_binary, json_compatible


def rejects(error, call):
    try:
        call()
    except error:
        return
    raise AssertionError("Invalid alignment/type was accepted")


def main():
    references = [True, True, True, False, False, None, None]
    predictions = [True, True, False, True, None, True, None]
    labels = ["invented-group-A"] * 3 + ["invented-group-B"] * 2 + ["invented-group-C"] * 2
    before = (references[:], predictions[:], labels[:])
    report = compare_binary(references, predictions, groups=labels)
    p = report["pooled"]
    assert p["coverage"] == {
        "planned": 7, "assessed": 4, "unavailable": 3,
        "missing_reference_only": 1, "missing_prediction_only": 1, "missing_both": 1,
        "assessed_fraction": Fraction(4, 7)}
    assert p["model"]["confusion"] == {
        "true_positive": 2, "false_negative": 1, "false_positive": 1, "true_negative": 0}
    assert p["model"]["accuracy"] == Fraction(1, 2)
    assert p["model"]["sensitivity"] == Fraction(2, 3) and p["model"]["specificity"] == 0
    assert p["model"]["balanced_accuracy"] == Fraction(1, 3)
    assert p["fixed_controls"]["all_yes"]["accuracy"] == Fraction(3, 4)
    assert p["fixed_controls"]["all_no"]["accuracy"] == Fraction(1, 4)
    assert p["model_minus_control_accuracy"] == {"all_yes": Fraction(-1, 4), "all_no": Fraction(1, 4)}
    assert all(c["balanced_accuracy"] == Fraction(1, 2) for c in p["fixed_controls"].values())

    groups = report["groups"]
    assert [g["ordinal"] for g in groups] == [1, 2, 3]
    assert groups[2]["coverage"]["assessed"] == 0
    assert groups[2]["model"]["accuracy"] is None
    assert all(g["model"]["balanced_accuracy"] is None for g in groups)
    assert sum(g["coverage"]["planned"] for g in groups) == p["coverage"]["planned"]
    assert sum(g["coverage"]["assessed"] for g in groups) == p["coverage"]["assessed"]
    for key in p["model"]["confusion"]:
        assert sum(g["model"]["confusion"][key] for g in groups) == p["model"]["confusion"][key]
    assert (references, predictions, labels) == before

    # Flipping both class meanings swaps sensitivity/specificity and the constants.
    flip = lambda values: [None if v is None else not v for v in values]
    reverse = compare_binary(flip(references), flip(predictions))["pooled"]
    assert reverse["model"]["accuracy"] == p["model"]["accuracy"]
    assert reverse["model"]["sensitivity"] == p["model"]["specificity"]
    assert reverse["model"]["specificity"] == p["model"]["sensitivity"]
    assert reverse["fixed_controls"]["all_yes"]["accuracy"] == p["fixed_controls"]["all_no"]["accuracy"]

    absent = compare_binary([True, True], [True, False])["pooled"]
    assert absent["model"]["accuracy"] == Fraction(1, 2)
    assert absent["model"]["specificity"] is None and absent["model"]["balanced_accuracy"] is None
    empty = compare_binary([], [], groups=[])
    assert empty["groups"] == []
    assert empty["pooled"]["coverage"]["assessed_fraction"] is None
    assert empty["pooled"]["model"]["accuracy"] is None
    assert all(c["accuracy"] is None for c in empty["pooled"]["fixed_controls"].values())
    assert compare_binary(iter(references), iter(predictions)) == compare_binary(references, predictions)
    encoded = json_compatible(report)
    assert encoded["pooled"]["model_minus_control_accuracy"]["all_yes"] == {"numerator": -1, "denominator": 4}
    text = json.dumps(encoded, allow_nan=False)
    assert all(label not in text for label in labels)

    rejects(ValueError, lambda: compare_binary([True], []))
    rejects(ValueError, lambda: compare_binary([True], [True], groups=[]))
    rejects(TypeError, lambda: compare_binary([1], [True]))
    rejects(TypeError, lambda: compare_binary([True], ["YES"]))
    rejects(TypeError, lambda: compare_binary([True], [True], groups=[1]))
    rejects(TypeError, lambda: compare_binary("", ""))
    print("PASS: invented same-cell arithmetic, coverage/groups, nulls, alignment/types and exact JSON.")


if __name__ == "__main__":
    main()
