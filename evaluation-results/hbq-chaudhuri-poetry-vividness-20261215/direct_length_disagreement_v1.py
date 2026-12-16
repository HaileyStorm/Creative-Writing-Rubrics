"""Post-hoc comparison using only the already-frozen, already-opened cohort."""
import hashlib
import itertools
import json
import random
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name, expected):
    raw = (ROOT / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Input bytes changed")
    return json.loads(raw)


def compare(rows):
    groups = {name: Counter() for name in ("same_direction", "opposite", "direct_tie", "length_tie", "both_tie")}
    for a, b in itertools.combinations(rows, 2):
        human = (a["human"] > b["human"]) - (a["human"] < b["human"])
        if not human:
            continue
        direct = (a["direct"] > b["direct"]) - (a["direct"] < b["direct"])
        length = (a["words"] > b["words"]) - (a["words"] < b["words"])
        category = ("both_tie" if not direct and not length else
                    "direct_tie" if not direct else "length_tie" if not length else
                    "same_direction" if direct == length else "opposite")
        g = groups[category]
        g["pairs"] += 1
        for name, direction in (("direct", direct), ("length", length)):
            g[name + ("_tie" if not direction else "_agree" if direction == human else "_oppose")] += 1
    return {name: dict(counts) for name, counts in groups.items()}


def score(groups, method):
    n = sum(g.get("pairs", 0) for g in groups.values())
    return (Fraction(sum(2 * g.get(method + "_agree", 0) + g.get(method + "_tie", 0)
                         for g in groups.values()), 2 * n) if n else None)


def main():
    pred_hash = "2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47"
    ref_hash = "820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208"
    pred = load("predictions-v2.private.json", pred_hash)
    ref = load("reference-v1.private.json", ref_hash)
    refs = {r["ordinal"]: r for r in ref["rows"]}
    if ref.get("prediction_sha256") != pred_hash or len(refs) != 25 or len(pred["rows"]) != 25:
        raise ValueError("Freeze mismatch")
    if {r["ordinal"] for r in pred["rows"]} != set(refs):
        raise ValueError("Item mismatch")
    rows = [{"human": Fraction(str(refs[r["ordinal"]]["vividness_mean"])),
             "direct": Fraction(str(r["direct"])), "words": Fraction(str(r["words"]))}
            for r in pred["rows"]]
    groups = compare(rows)
    assert sum(g.get("pairs", 0) for g in groups.values()) == 299
    assert score(groups, "direct") == Fraction(444, 598)
    assert score(groups, "length") == Fraction(425, 598)
    rng = random.Random(20261216)
    deltas = []
    for _ in range(2000):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        trial = compare(sample)
        d, w = score(trial, "direct"), score(trial, "length")
        if d is not None and w is not None:
            deltas.append(float(d - w))
    deltas.sort()
    output = {"policy": "posthoc_direct_length_disagreement_v1", "prediction_sha256": pred_hash,
              "reference_sha256": ref_hash, "poems": len(rows), "strict_reference_pairs": 299,
              "groups": groups, "direct_minus_length": float(score(groups, "direct") - score(groups, "length")),
              "poem_bootstrap_95": [deltas[int(.025 * (len(deltas)-1))], deltas[int(.975 * (len(deltas)-1))]],
              "limitations": "Post-hoc exposed development cohort; pairs share poems and readers, and bootstrap conditions on observed reader means. Different model and human contexts. Not a causal, independent-confirmation, or population claim."}
    raw = (json.dumps(output, indent=2, sort_keys=True) + "\n").encode()
    path = ROOT / "direct-length-disagreement-v1.json"
    with path.open("xb") as f:
        f.write(raw)
    print(json.dumps(output, sort_keys=True))
    print("sha256", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
