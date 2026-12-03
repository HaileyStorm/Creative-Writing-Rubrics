"""Finite retrospective oracle ceiling; input is one pinned aggregate projection."""
import argparse
import hashlib
import json
import os
from fractions import Fraction
from pathlib import Path

INPUT_SHA = "dc673d9b069a8b557b9f1e511fbf80f1574ff50d8f68b688f4cf3b544114bc4e"
CELLS = ("NN", "NY", "YN", "YY")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(value):
    if isinstance(value, Fraction):
        return {"numerator": value.numerator, "denominator": value.denominator}
    raise TypeError(type(value).__name__)


def canonical(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False, default=exact) + "\n").encode()


def counts(value):
    require(type(value) is dict and set(value) == set(CELLS), "Confusion shape differs")
    require(all(type(n) is int and n >= 0 for n in value.values()), "Nonnegative integer counts required")
    return value


def analyze(data):
    require(data["schema"] == "ttcw14_saved_majority_confusion_projection_v1", "Projection schema differs")
    rows = data["tests"]
    require(type(rows) is list and len(rows) == 14, "All fourteen tests required")
    require([r["test"] for r in rows] == list(range(1, 15))
            and all(type(r["test"]) is int for r in rows), "Ordered distinct test IDs required")
    pooled = {k: 0 for k in CELLS}
    table = []
    for row in rows:
        require(set(row) == {"test", "unassessed", "confusion"}, "Unexpected per-test field")
        c = counts(row["confusion"])
        require(sum(c.values()) == 35 and type(row["unassessed"]) is int
                and row["unassessed"] == 1, "Fixed per-test denominator differs")
        for key in CELLS:
            pooled[key] += c[key]
        table.append({"test": row["test"], "assessed": 35, "unassessed": 1,
                      "observed_correct": c["NN"] + c["YY"],
                      "observed_errors": c["NY"] + c["YN"],
                      "false_positive": c["NY"], "false_negative": c["YN"]})
    require(pooled == counts(data["pooled_confusion"])
            == {"NN": 293, "NY": 124, "YN": 41, "YY": 32}, "Pooled counts differ")
    require(type(data["planned_story_test_cells"]) is int
            and data["planned_story_test_cells"] == 504, "Full planned denominator differs")
    total = sum(pooled.values())
    observed = pooled["NN"] + pooled["YY"]
    no_correct = pooled["NN"] + pooled["NY"]
    yes_correct = pooled["YY"] + pooled["YN"]
    ordering = sorted(table, key=lambda r: (-r["observed_errors"], r["test"]))
    frontier = []
    for budget in range(15):
        selected = ordering[:budget]
        gain = sum(r["observed_errors"] for r in selected)
        correct = observed + gain
        frontier.append({"perfectly_repaired_tests": budget,
                         "one_outcome_informed_maximizing_set": sorted(r["test"] for r in selected),
                         "maximum_corrected_observed_errors": gain,
                         "maximum_observed_correct": correct,
                         "assessed_accuracy_ceiling": Fraction(correct, total),
                         "ceiling_minus_always_NO": Fraction(correct - no_correct, total),
                         "ceiling_minus_always_YES": Fraction(correct - yes_correct, total)})
    focused_gain = sum(r["observed_errors"] for r in table if r["test"] in (12, 13))
    return {
        "schema": "ttcw14_finite_oracle_repair_budget_frontier_v1",
        "timing": "Outcome-informed retrospective upper bound; not preregistered candidate selection.",
        "unit": "Expert-majority story/test cell; no individual-ballot oracle is asserted.",
        "planned_tests": 14, "planned_story_test_cells": 504,
        "assessed_story_test_cells": total, "unassessed_story_test_cells": 14,
        "all_planned_accuracy": None,
        "all_planned_accuracy_reason": "The fourteen unassessed cells stay missing, not errors or imputed outcomes.",
        "constant_controls": {
            "always_NO": {"assessed_correct": no_correct, "assessed_accuracy": Fraction(no_correct, total)},
            "always_YES": {"assessed_correct": yes_correct, "assessed_accuracy": Fraction(yes_correct, total)}},
        "observed_model": {"assessed_correct": observed, "assessed_accuracy": Fraction(observed, total)},
        "per_test_aggregate": table, "frontier": frontier,
        "minimum_oracle_budget_to_strictly_exceed_always_NO": next(
            r["perfectly_repaired_tests"] for r in frontier if r["maximum_observed_correct"] > no_correct),
        "focused_tests_12_13": {"tests": [12, 13], "correctable_observed_errors": focused_gain,
            "assessed_correct_ceiling": observed + focused_gain,
            "assessed_accuracy_ceiling": Fraction(observed + focused_gain, total),
            "ceiling_minus_always_NO": Fraction(observed + focused_gain - no_correct, total)},
        "oracle_definition": "Perfectly correct every observed model error on any k chosen tests, preserve every originally correct decision, leave all other tests and every denominator unchanged. Maximize over all fourteen-test subsets of cardinality k.",
        "interpretation": [
            "The curve is an optimistic upper bound, not observed repair performance, an attainable forecast, or a prospective mechanism effect.",
            "Maximizing sets use exposed error totals; they are not selected or recommended prospective candidates.",
            "Constant controls stay fixed over the same assessed cells; no per-test majority control is fitted.",
            "All fourteen tests remain, including single-reference-class tests; no macro balanced-accuracy estimate is supplied.",
            "Shared stories, twelve plots, tests and assessor codes create dependence. No independent-vote, confidence, causal, population or promotion claim.",
            "This is the historical TTCW14 concise-evidence comparator, not full CWR or current-model validation.",
            "A repair may introduce new errors or alter applicability; either would fall outside this optimistic error-correction model.",
            "Individual-ballot repairs are excluded: one shared binary decision cannot necessarily satisfy disagreeing assessors simultaneously."],
        "source_aggregate_sha256": data["source_report_sha256"],
        "source_terminal_sha256": data["source_terminal_sha256"],
        "provider_calls": 0, "target_records_opened": False, "native_admission_replayed": False}


def create(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    require(path.read_bytes() == raw, "Output readback differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    stage = Path(__file__).resolve().parent
    require(args.output.is_absolute() and args.output.parent == stage
            and not args.output.exists(), "Fresh direct-child output required")
    input_path = stage / "input-projection.json"
    raw = input_path.read_bytes()
    require(sha(raw) == INPUT_SHA, "Exact aggregate projection differs")
    source_path = stage / "analyze.py"
    source = source_path.read_bytes()
    report = analyze(json.loads(raw))
    report["input_projection_sha256"] = INPUT_SHA
    report["implementation_sha256"] = sha(source)
    require(input_path.read_bytes() == raw and source_path.read_bytes() == source, "Captured input/source changed")
    args.output.mkdir()
    files = {"report.json": canonical(report), "input-projection.json": raw, "analyze.py": source}
    for name, payload in files.items():
        create(args.output / name, payload)
    terminal = {"schema": "ttcw14_oracle_frontier_terminal_v1", "status": "completed",
                "files": {name: {"bytes": len(payload), "sha256": sha(payload)} for name, payload in files.items()},
                "provider_calls": 0, "target_records_opened": False,
                "scope": "Saved aggregate arithmetic only; no native replay or independent scientific sample."}
    create(args.output / "terminal.json", canonical(terminal))
    print(json.dumps({"status": "completed", "report_sha256": sha(files["report.json"])}))


if __name__ == "__main__":
    main()
