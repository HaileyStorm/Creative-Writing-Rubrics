"""Check public pair partitions and the frozen screen; no private inputs."""
from fractions import Fraction
import json
from pathlib import Path

a = json.loads((Path(__file__).resolve().parent / "aggregate.json").read_text(encoding="utf-8"))
c = a["counts"]
if (a["completed_cases"], a["cases_with_both_predictions"], a["cases_with_valid_reference"]) != (32, 32, 32):
    raise ValueError("case coverage")
if c["planned_pairs"] != 32 * 31 // 2 or c["reference_ties"] + c["strict_reference_pairs"] != c["planned_pairs"] or c["common_strict_pairs"] != 468:
    raise ValueError("pair coverage")
credits = {}
for name, row in a["methods"].items():
    if row["match"] + row["tie"] + row["opposition"] != c["common_strict_pairs"]:
        raise ValueError("pair partition: " + name)
    score = Fraction(2 * row["match"] + row["tie"], 2 * c["common_strict_pairs"])
    if score != Fraction(row["credit"]):
        raise ValueError("pair credit: " + name)
    credits[name] = score
if c["direct_ties"] != 298 or c["seven_resolves_direct_tie"] + c["seven_leaves_direct_tie"] != c["direct_ties"]:
    raise ValueError("tie resolution")
passed = (a["cases_with_both_predictions"] >= 24 and c["common_strict_pairs"] >= 200 and credits["direct_then_seven"] - credits["direct"] >= Fraction(3,100) and credits["direct_then_seven"] - credits["direct_then_longer"] >= Fraction(3,100))
if a["screen"] != ("passed" if passed else "failed"):
    raise ValueError("screen")
print(json.dumps({"screen": a["screen"], "common_strict_pairs": c["common_strict_pairs"], "credits": {k: float(v) for k,v in credits.items()}}, sort_keys=True))
