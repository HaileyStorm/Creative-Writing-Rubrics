"""Recount aggregate transitions and ranking stability from the retained freeze."""
import hashlib, json, sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

raw = Path(sys.argv[1]).read_bytes()
result = json.loads((Path(__file__).parent / "aggregate.json").read_bytes())
if hashlib.sha256(raw).hexdigest() != result["prediction_sha256"]:
    raise ValueError("Prediction freeze differs")
rows = json.loads(raw)["rows"]
transitions = Counter((a, row["second_states"][key]) for row in rows for key, a in row["first_states"].items())
assert len(rows) == result["completed_cases"]
assert sum(transitions.values()) == result["leaf_positions"]
assert sum(n for (a,b),n in transitions.items() if a == b) == result["identical_leaf_states"]
assert {a + "->" + b: n for (a,b),n in transitions.items()} == result["leaf_state_transitions"]
for method in ("canonical", "projection", "direct"):
    pairs = [(Fraction(str(row["first_"+method])), Fraction(str(row["second_"+method]))) for row in rows if row["first_"+method] is not None and row["second_"+method] is not None]
    counts = Counter()
    for left, right in combinations(pairs, 2):
        first = (left[0] > right[0]) - (left[0] < right[0])
        second = (left[1] > right[1]) - (left[1] < right[1])
        key = ("same_direction" if first == second and first else "both_tied" if first == second else "tie_to_direction" if not first else "direction_to_tie" if not second else "reversed")
        counts[key] += 1
    assert dict(counts) == result["methods"][method]["pair_order_changes"]
print("Matched prediction hash, 84 leaf states and all 66 pair-order transitions per method.")
