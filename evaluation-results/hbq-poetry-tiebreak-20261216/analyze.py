"""Compare fixed lexicographic poetry-score rules on two retained panels."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

PINS = {
    "chaudhuri": ("chaudhuri-poetry-source-20261215", "predictions-v2.private.json",
                  "2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47",
                  "820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208", "vividness_mean"),
    "porter_machery": ("porter-machery-poetry-source-20261216", "predictions-v1.private.json",
                       "3678955959891c4516904ad1dce44d44cf8f2f00ce81e4daf8e318d6b1b6f7ff",
                       "d54e707395eb4fa8f39406c7aa97a0d1f2ac9755f990ccdc34d942930c3f7eeb", "imagery_mean"),
}
RULES = {"cwr": ("canonical",), "direct": ("direct",), "words": ("words",),
         "cwr_then_direct": ("canonical", "direct"), "direct_then_cwr": ("direct", "canonical"),
         "direct_then_words": ("direct", "words")}


def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("input hash mismatch")
    return json.loads(raw)


def summarize(root, spec):
    folder, name, prediction_hash, reference_hash, field = spec
    prediction = read(root / folder / name, prediction_hash)
    reference = read(root / folder / "reference-v1.private.json", reference_hash)
    if reference["prediction_sha256"] != prediction_hash:
        raise ValueError("reference binding mismatch")
    refs = {row["ordinal"]: Fraction(str(row[field])) for row in reference["rows"]}
    ids = [row["ordinal"] for row in prediction["rows"]]
    if len(refs) != len(reference["rows"]) or len(set(ids)) != len(ids) or set(ids) != set(refs):
        raise ValueError("duplicate or missing study identities")
    rows = [{"reference": refs[row["ordinal"]],
             "canonical": Fraction(str(row["cwr"]["canonical"])),
             "direct": Fraction(str(row["direct"])), "words": Fraction(str(row["words"]))}
            for row in prediction["rows"]]
    counters = {name: Counter() for name in RULES}
    reference_ties = 0
    for a, b in combinations(rows, 2):
        ref = (a["reference"] > b["reference"]) - (a["reference"] < b["reference"])
        if not ref:
            reference_ties += 1
            continue
        for name, fields in RULES.items():
            left, right = tuple(a[k] for k in fields), tuple(b[k] for k in fields)
            direction = (left > right) - (left < right)
            counters[name]["agree" if direction == ref else "tie" if direction == 0 else "oppose"] += 1
    methods = {}
    for name, counts in counters.items():
        a, t, o = (counts[k] for k in ("agree", "tie", "oppose"))
        methods[name] = {"agree": a, "tie": t, "oppose": o,
                         "half_tie_credit": float(Fraction(2*a+t, 2*(a+t+o)))}
    return {"cases": len(rows), "reference_ties": reference_ties, "methods": methods,
            "prediction_sha256": prediction_hash, "reference_sha256": reference_hash}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-root", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    data = {"policy": "posthoc_lexicographic_poetry_v1",
            "panels": {k: summarize(args.source_root, v) for k, v in PINS.items()},
            "limitations": ["posthoc reused development panels", "paired comparisons share poems and readers",
                            "vividness and imagery are related but not identical", "not independent confirmation"]}
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
