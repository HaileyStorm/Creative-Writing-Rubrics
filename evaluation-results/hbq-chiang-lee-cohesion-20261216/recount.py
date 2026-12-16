"""Recount the completed Chiang–Lee cohesion comparison without its analyzer."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys


ROOT = Path(sys.argv[1]) if len(sys.argv) == 2 else None
PREDICTION_SHA = "01d9e84738c5a9626be2092ced2b5b61385f6efee8916068d8b0c75bcc86753a"
REFERENCE_SHA = "40f0337ba1f084a003c06cbae41cb1998d4354da48cfc4309b1214c69e4eaed0"


def load(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError("Source bytes differ")
    return json.loads(data)


def sign(a, b):
    return (a > b) - (a < b)


def main():
    if ROOT is None:
        raise SystemExit("usage: python recount.py <private-study-directory>")
    predictions = load(ROOT / "predictions-v1.private.json", PREDICTION_SHA)
    references = load(ROOT / "references-v1.private.json", REFERENCE_SHA)
    if references.get("prediction_sha256") != PREDICTION_SHA:
        raise ValueError("Reference binding differs")
    reference = {(r["prompt_group_sha256"], r["story_sha256"]): r["cohesion_ratings"] for r in references["rows"]}
    groups = defaultdict(list)
    for row in predictions["rows"]:
        key = (row["prompt_group_sha256"], row["story_sha256"])
        if key not in reference:
            raise ValueError("Missing or duplicate reference")
        ratings = reference.pop(key)
        if ratings is None:
            human = None
        elif len(ratings) == 3 and all(type(x) is int and 1 <= x <= 5 for x in ratings):
            human = sum(ratings)
        else:
            raise ValueError("Unexpected reference")
        value = row["cwr"]
        groups[key[0]].append({"human": human, "direct": row["direct"],
                               "projection": Fraction(str(value["confidence_projection"])) if value["confidence_projection"] is not None else None,
                               "canonical": value["canonical"], "words": row["words"]})
    if reference or len(groups) != 24 or any(len(v) != 2 for v in groups.values()):
        raise ValueError("Pair membership differs")
    counts = {k: Counter() for k in ("direct", "candidate", "canonical", "words")}
    reference_ties = missing = direct_ties_all = altered_direct = 0
    for a, b in groups.values():
        if any(x[k] is None for x in (a, b) for k in ("human", "direct", "projection", "canonical")):
            missing += 1
            continue
        direct = sign(a["direct"], b["direct"])
        candidate = direct or sign(a["projection"], b["projection"])
        direct_ties_all += direct == 0
        altered_direct += direct != candidate
        human = sign(a["human"], b["human"])
        if human == 0:
            reference_ties += 1
            continue
        choices = {"direct": direct, "candidate": candidate,
                   "canonical": sign(a["canonical"], b["canonical"]), "words": sign(a["words"], b["words"])}
        for method, value in choices.items():
            counts[method]["tie" if value == 0 else "agree" if value == human else "oppose"] += 1
    n = 24 - missing - reference_ties
    methods = {}
    for method, result in counts.items():
        if sum(result.values()) != n:
            raise ValueError("Pair accounting differs")
        methods[method] = {"agree": result["agree"], "oppose": result["oppose"], "tie": result["tie"],
                           "credit": float(Fraction(2*result["agree"] + result["tie"], 2*n)) if n else None}
    result = {"planned_pairs": 24, "strict_pairs": n, "reference_ties": reference_ties, "missing_pairs": missing,
              "direct_ties_all_comparable_pairs": direct_ties_all, "candidate_changed_direct_orderings": altered_direct,
              "methods": methods}
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
