"""Recompute the seven-word comparison from verified, restricted projections."""
import json
from math import isclose
from pathlib import Path
import sys

from analyze import LIMITS, analyze
from baselines import predictions
from design import canonical, digest, plan
from inventory import inventory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hbqrs.repeat_rank_v1 import compare_repeat_methods

PLAN = "6099308db611ef0336400c70d66de0c2e457aadd942dc73ae606971e8222092e"


def compare(root, norms, frozen, references):
    design = plan(root)
    if digest(canonical(design)) != PLAN or frozen["plan"] != PLAN:
        raise ValueError("Design mismatch")
    if references["prediction_sha256"] != digest(canonical(frozen) + "\n"):
        raise ValueError("Reference projection belongs to another freeze")
    scores = [{k: {} for k in LIMITS} for _ in range(2)]
    sessions = set()
    for row, job in zip(frozen["rows"], design["schedule"], strict=True):
        if any(row[k] != value for k, value in job.items()):
            raise ValueError("Wrong schedule or text")
        sessions.add(row["session_sha256"])
        t, key, arm = row["slot"]
        fields = {"split": {"resolution": "resolution", "function": "function"},
                  "direct": {"vividness": "direct"}, "graded": {"level": "graded"}}[arm]
        if row["scores"].keys() != fields.keys():
            raise ValueError("Unexpected projection fields")
        for field, method in fields.items():
            scores[t][method][key] = row["scores"][field]
    if len(sessions) != 162:
        raise ValueError("Repeated session identity")
    cases = {k: b for k, (b, w, _) in inventory(root).items() if w == 7}
    ratings = references["ratings"]
    if ratings.keys() != cases.keys():
        raise ValueError("Wrong reader projection membership")
    readers = [f"P{i}" for i in range(101, 152)]
    for panel in ratings.values():
        if not panel.keys() <= set(readers) or any(type(x) is not int or not 1 <= x <= 7
                                                  for x in panel.values()):
            raise ValueError("Bad reader projection")
    ids = sorted(cases)
    votes = [[ratings[k].get(r, 0) for r in readers] for k in ids]
    passes = [{m: [p[m][k] for k in ids] for m in LIMITS} for p in scores]
    lookup = predictions(root, norms)
    result = analyze(votes, [cases[k] for k in ids], passes, [lookup[k][3] for k in ids])
    repeated = compare_repeat_methods(*scores, ratings, score_bounds=LIMITS,
                                      shared_readers=True, baseline="graded")
    shared = result["panels"]["shared"]
    for key, rows in repeated["methods"].items():
        report = rows["common"]
        stats = shared["methods"][key]
        if (report["strict_reference_pairs"] != shared["strict"]
                or report["missing_reference_pairs"] != result["no_overlap"]
                or report["tied_reference_pairs"] != result["reader_ties"]):
            raise ValueError("Reference pairs differ")
        for metric, estimate in zip(("first_credit", "repeat_credit", "net_stable"),
                                    [*stats["credit"], stats["net_stable"]], strict=True):
            x, y = report[metric], estimate["point"]
            if x != y and (x is None or y is None or not isclose(x, y, abs_tol=1e-12)):
                raise ValueError("Independent repeat calculation differs")
    return {"comparison": result, "repeats": {k: v["common"] for k, v in repeated["methods"].items()}}


if __name__ == "__main__":
    root, norms, predictions_file, references_file = map(Path, sys.argv[1:])
    output = compare(root, norms, json.loads(predictions_file.read_bytes()),
                     json.loads(references_file.read_bytes()))
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))
