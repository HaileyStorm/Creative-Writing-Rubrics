"""Research-only pair-specific common-assessed projection for PsychDepth reports.

Not a replacement for CWR's normal score or a general quality comparator.
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path

LADDER_MODULE = "core.holistic_artistic_success"


def map_groups(score, role):
    groups = score["domains"] if role == "domain" else score["penalties"]
    result = {}
    for group in groups:
        group_id = group["domain_id"] if role == "domain" else group["module_id"]
        if group_id in result:
            raise ValueError("Duplicate scoring group")
        questions = {}
        for question in group["questions"]:
            qid = question["question_id"]
            if qid in questions:
                raise ValueError("Duplicate criterion within group")
            questions[qid] = question
        points = group["nominal_points"] if role == "domain" else group["cap_points"]
        result[group_id] = {"points": Fraction(str(points)), "questions": questions}
    return result


def project(a, b):
    maps = {(role, side): map_groups(score, role)
            for role in ("domain", "penalty") for side, score in (("a", a), ("b", b))}
    for role in ("domain", "penalty"):
        if maps[role, "a"].keys() != maps[role, "b"].keys():
            raise ValueError("Different scoring-group structures")
    ladder = []
    for group in maps["domain", "a"].values():
        ladder.extend(qid for qid, q in group["questions"].items() if q.get("module_id") == LADDER_MODULE)
    if len(ladder) != 4 or len(set(ladder)) != 4:
        raise ValueError("Unexpected holistic ladder")
    ladder_eligible = all(
        any(qid in group["questions"] and group["questions"][qid]["verdict"] in {"YES", "NO"}
            for group in maps["domain", side].values())
        for side in ("a", "b") for qid in ladder
    )
    base = {"a": Fraction(), "b": Fraction()}
    penalty = {"a": Fraction(), "b": Fraction()}
    active_points = Fraction()
    retained, planned, missing_groups = 0, 0, 0
    for role in ("domain", "penalty"):
        for group_id, left in maps[role, "a"].items():
            right = maps[role, "b"][group_id]
            if left["points"] != right["points"] or left["questions"].keys() != right["questions"].keys():
                raise ValueError("Scoring structure differs")
            selected = []
            for qid, lq in left["questions"].items():
                rq = right["questions"][qid]
                if lq.get("module_id") != rq.get("module_id") or Fraction(str(lq["weight"])) != Fraction(str(rq["weight"])):
                    raise ValueError("Question identity or displayed weight differs")
                planned += 1
                if lq["verdict"] not in {"YES", "NO"} or rq["verdict"] not in {"YES", "NO"}:
                    continue
                if role == "domain" and qid in ladder and not ladder_eligible:
                    continue
                selected.append((lq, rq, Fraction(str(lq["weight"]))))
            retained += len(selected)
            denom = sum((weight for _, _, weight in selected), Fraction())
            if not denom:
                missing_groups += 1
                continue
            if role == "domain":
                active_points += left["points"]
                for side, index in (("a", 0), ("b", 1)):
                    base[side] += left["points"] * sum((item[2] for item in selected if item[index]["verdict"] == "YES"), Fraction()) / denom
            else:
                for side, index in (("a", 0), ("b", 1)):
                    penalty[side] += left["points"] * sum((item[2] for item in selected if item[index]["verdict"] == "NO"), Fraction()) / denom
    if not active_points:
        return None
    scores = {side: max(Fraction(), base[side] * 100 / active_points - penalty[side]) for side in ("a", "b")}
    return {"direction": (scores["a"] > scores["b"]) - (scores["a"] < scores["b"]),
            "retained": retained, "planned": planned, "missing_groups": missing_groups,
            "ladder_retained": ladder_eligible}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    args = parser.parse_args()
    reports = [json.loads(p.read_bytes()) for p in (args.left, args.right)]
    if any(r.get("status") != "SCORED" or r.get("hard_gate_status") != "VALID" for r in reports):
        parser.error("both reports must be scored and hard-gate valid")
    print(json.dumps(project(*reports), sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
