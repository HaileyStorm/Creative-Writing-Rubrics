"""Attribute observed score differences in the ten public reports, without new votes."""
import json
from collections import Counter
from itertools import combinations, product
from math import isclose
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "the-part-that-arrives-first-repeatability/results"


def read(path):
    report = json.loads(path.read_bytes())
    groups = {}
    score = 100
    for group in report["domains"] + report["penalties"]:
        name = group.get("domain_id") or group["module_id"]
        cap = group.get("nominal_points") or group["cap_points"]
        rows = {q["question_id"]: (q["weight"], q["verdict"]) for q in group["questions"]}
        assessed = sum(w for w, v in rows.values() if v in ("YES", "NO"))
        rate = sum(w for w, v in rows.values() if v == "NO") / assessed
        score -= cap * rate
        groups[name] = cap, rows, assessed, rate
    if (sum(d["nominal_points"] for d in report["domains"]) != 100
            or not isclose(score, report["final_score"]["observed"], abs_tol=0.000051)):
        raise ValueError(path)
    return score, groups


def compare(left, right):
    parts = Counter()
    if left[1].keys() != right[1].keys():
        raise ValueError("group mismatch")
    for name, (cap, rows, a, r) in left[1].items():
        other_cap, other, b, s = right[1][name]
        if cap != other_cap or rows.keys() != other.keys():
            raise ValueError(name)
        for key, (weight, x) in rows.items():
            w, y = other[key]
            if w != weight:
                raise ValueError(key)
            if x == y:
                continue
            dx, dy = x in ("YES", "NO"), y in ("YES", "NO")
            kind = "flip" if dx and dy else "assessment"
            difference = (x == "NO") - (y == "NO") - (r + s) / 2 * (dx - dy)
            parts[kind, name, key] -= cap * weight * difference / ((a + b) / 2)
    if not isclose(sum(parts.values()), left[0] - right[0], abs_tol=1e-10):
        raise ValueError("unreconciled score")
    return parts


def main():
    small, single = [
        [read(ROOT / arm / f"run-{i:02d}-score.json") for i in range(1, 6)]
        for arm in ("hbq_batched_24", "hbq_single_batch")
    ]
    for arm in (small, single):
        print("mean, within mean absolute gap", mean(x[0] for x in arm),
              mean(abs(x[0] - y[0]) for x, y in combinations(arm, 2)))
    cross = [compare(x, y) for x, y in product(small, single)]
    print("positive gaps", sum(sum(p.values()) > 0 for p in cross), "of", len(cross))
    for index in range(3):
        totals = Counter()
        for parts in cross:
            for key, value in parts.items():
                totals[key[index]] += value / len(cross)
        for name, value in sorted(totals.items(), key=lambda item: -abs(item[1])):
            print(name, round(value, 6))
    for kind in ("flip", "assessment", "total"):
        values = [sum(v for k, v in parts.items() if kind in ("total", k[0])) for parts in cross]
        omitted = [mean(v for i, v in enumerate(values) if i // 5 != a and i % 5 != b)
                   for a, b in product(range(5), repeat=2)]
        print(kind, "omit one per arm", min(omitted), max(omitted))


if __name__ == "__main__":
    main()
