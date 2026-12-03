"""Independent exhaustive subset oracle; imports no analysis or historical code."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def rational(value):
    require(type(value) is dict and set(value) == {"numerator", "denominator"}
            and type(value["numerator"]) is int and type(value["denominator"]) is int
            and value["denominator"] > 0, "Exact fraction required")
    return Fraction(value["numerator"], value["denominator"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    args = parser.parse_args()
    raw = (args.run / "input-projection.json").read_bytes()
    require(sha(raw) == "dc673d9b069a8b557b9f1e511fbf80f1574ff50d8f68b688f4cf3b544114bc4e", "Aggregate projection changed")
    data = json.loads(raw)
    report_raw = (args.run / "report.json").read_bytes()
    report = json.loads(report_raw)
    terminal = json.loads((args.run / "terminal.json").read_bytes())
    require(terminal["status"] == "completed"
            and set(terminal["files"]) == {"report.json", "input-projection.json", "analyze.py"}, "Run incomplete")
    for name, pin in terminal["files"].items():
        value = (args.run / name).read_bytes()
        require(pin == {"bytes": len(value), "sha256": sha(value)}, "Terminal binding differs")
    require(report["implementation_sha256"] == sha((args.run / "analyze.py").read_bytes())
            and report["input_projection_sha256"] == sha(raw), "Source/input binding differs")
    rows = data["tests"]
    require(len(rows) == 14 and [r["test"] for r in rows] == list(range(1, 15)), "Full test membership differs")
    c = [r["confusion"] for r in rows]
    correct = sum(r["NN"] + r["YY"] for r in c)
    errors = [r["NY"] + r["YN"] for r in c]
    no_correct = sum(r["NN"] + r["NY"] for r in c)
    yes_correct = sum(r["YY"] + r["YN"] for r in c)
    require((correct, no_correct, yes_correct, sum(errors)) == (325, 417, 73, 165), "Base counts differ")
    maxima = [-1] * 15
    ties = [0] * 15
    for mask in range(1 << 14):
        selected = [i for i in range(14) if mask & (1 << i)]
        budget = len(selected)
        gain = sum(errors[i] for i in selected)
        if gain > maxima[budget]:
            maxima[budget], ties[budget] = gain, 1
        elif gain == maxima[budget]:
            ties[budget] += 1
    require(len(report["frontier"]) == 15, "Incomplete budget frontier")
    for budget, row in enumerate(report["frontier"]):
        optimum = correct + maxima[budget]
        ids = row["one_outcome_informed_maximizing_set"]
        require(len(ids) == len(set(ids)) == budget and all(type(i) is int and 1 <= i <= 14 for i in ids), "Invalid maximizing set")
        require(sum(errors[i - 1] for i in ids) == maxima[budget]
                and row["perfectly_repaired_tests"] == budget
                and row["maximum_corrected_observed_errors"] == maxima[budget]
                and row["maximum_observed_correct"] == optimum, "Subset maximum differs")
        require(rational(row["assessed_accuracy_ceiling"]) == Fraction(optimum, 490)
                and rational(row["ceiling_minus_always_NO"]) == Fraction(optimum - no_correct, 490)
                and rational(row["ceiling_minus_always_YES"]) == Fraction(optimum - yes_correct, 490), "Frontier fraction differs")
    require(report["minimum_oracle_budget_to_strictly_exceed_always_NO"] == next(
        k for k, gain in enumerate(maxima) if correct + gain > no_correct), "Budget threshold differs")
    focus = report["focused_tests_12_13"]
    require(errors[11] + errors[12] == focus["correctable_observed_errors"] == 52
            and focus["assessed_correct_ceiling"] == 377
            and rational(focus["assessed_accuracy_ceiling"]) == Fraction(377, 490)
            and rational(focus["ceiling_minus_always_NO"]) == Fraction(-40, 490), "Focused pair differs")
    require(report["planned_tests"] == 14 and report["planned_story_test_cells"] == 504
            and report["assessed_story_test_cells"] == 490 and report["unassessed_story_test_cells"] == 14
            and report["all_planned_accuracy"] is None, "Missingness/denominator differs")
    require(report["provider_calls"] == 0 and report["target_records_opened"] is False
            and report["native_admission_replayed"] is False, "Scope differs")
    print(json.dumps({"status": "verified_exhaustively", "subsets_checked": 1 << 14,
                      "report_sha256": sha(report_raw), "max_correct_by_budget": [correct + x for x in maxima],
                      "cooptimal_subsets_by_budget": ties, "minimum_strict_NO_budget": 5}))


if __name__ == "__main__":
    main()
