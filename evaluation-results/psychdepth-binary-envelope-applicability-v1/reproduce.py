"""Reproduce an aggregate applicability audit from private frozen study files.

The private freeze and scores are not distributed. No reader ratings, prose,
prompts or native receipts are read. Matching applicability is not sufficient
to establish full comparability.
"""
from collections import Counter, defaultdict
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median

from hbqrs import decision_readiness

FREEZE_SHA256 = "dfd4f04e874a9886c2aa976e384645d00973b7f1ebb1b08746671e361bcd0296"


def read(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Changed input: {path.name}")
    return json.loads(raw)


def membership(score):
    result = {}
    for role, groups in (("domain", score["domains"]), ("penalty", score["penalties"])):
        for group in groups:
            group_id = group["domain_id"] if role == "domain" else group["module_id"]
            for question in group["questions"]:
                key = (role, group_id, question.get("module_id", group.get("module_id")), question["question_id"])
                if key in result:
                    raise ValueError("Ambiguous repeated report criterion")
                result[key] = question["verdict"] != "NOT_APPLICABLE"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freeze", type=Path, help="Private frozen envelope JSON")
    parser.add_argument("scores_root", type=Path, help="Private root containing case-NNN/cwr-run/score.json")
    args = parser.parse_args()
    frozen = read(args.freeze, FREEZE_SHA256)
    groups = defaultdict(list)
    for entry in frozen["cases"]:
        score = read(args.scores_root / f"case-{entry['case']:03d}/cwr-run/score.json", entry["score_sha256"])
        groups[entry["premise_id"]].append((entry["envelope"], membership(score), score))
    counts, comparator = Counter(), Counter()
    differences = []
    for group in groups.values():
        for (a, am, ar), (b, bm, br) in combinations(group, 2):
            if am.keys() != bm.keys():
                raise ValueError("Criterion structures differ")
            separated = a["lower"] - .00005 > b["upper"] + .00005 or b["lower"] - .00005 > a["upper"] + .00005
            diff = sum(am[key] != bm[key] for key in am)
            counts[("separated" if separated else "overlap", "same" if not diff else "different")] += 1
            differences.append(diff)
            if separated:
                decision = decision_readiness.interval_comparison(ar, br)
                comparator[(decision["relation"], decision["reason"])] += 1
    if len(frozen["cases"]) != 51 or len(groups) != 10 or len(differences) != 110:
        raise ValueError("Unexpected frozen panel")
    result = {
        "policy": "psychdepth_reported_applicability_audit_v1",
        "freeze_sha256": FREEZE_SHA256,
        "cases": 51, "premises": 10, "within_premise_pairs": 110,
        "separated_same_applicability": counts[("separated", "same")],
        "separated_different_applicability": counts[("separated", "different")],
        "overlap_same_applicability": counts[("overlap", "same")],
        "overlap_different_applicability": counts[("overlap", "different")],
        "differing_applicability_criteria_per_pair": {
            "minimum": min(differences), "median": median(differences), "maximum": max(differences)},
        "existing_historical_comparator_on_separated_pairs": [
            {"relation": relation, "reason": reason, "count": count}
            for (relation, reason), count in sorted(comparator.items())],
        "limitations": [
            "Selected, previously exposed development cohort; pairs share stories and premises.",
            "Binary ranges assume fixed known verdicts and NOT_APPLICABLE states; they do not include other applicability resolutions.",
            "Membership checks saved domain and penalty identities and NOT_APPLICABLE flags only.",
            "Matching membership does not establish matching prompt, evidence, weights or full context.",
            "The existing comparator evaluates historical saved intervals, not the separate binary ranges.",
            "Numeric separation is not proof of valid comparison or human alignment.",
        ],
    }
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
