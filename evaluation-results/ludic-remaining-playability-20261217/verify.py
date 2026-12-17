"""Check the published aggregate against the independent pair recount."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
expected = {
    "aggregate.json": "87074f44ab3ecf27f6899c7e42e38765051a35a612d7f9f51efccfd0ea484e77",
    "recount.json": "b5110fe1589937214d66cc6aade8c68c6fd2b0d3386dc2d3a5d40f889d2bdb99",
}
data = {}
for name, digest in expected.items():
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{name}: unexpected bytes")
    data[name] = json.loads(raw)
a, r = data["aggregate.json"], data["recount.json"]
assert (a["planned"], a["matched"], r["matched_cases"]) == (48, 43, 43)
assert a["reference_states"] == {"eligible": 43, "insufficient_raters": 5}
for scope, group in a["partitions"].items():
    other = r["partitions"][scope]
    assert group["strict_pairs"] == other["strict_pairs"]
    assert group["reference_ties"] == other["reference_ties"]
    for name, method in group["methods"].items():
        counts = {key: method[key] for key in ("agree", "oppose", "tie")}
        assert counts == other["methods"][name]
        assert sum(counts.values()) == group["strict_pairs"]
        assert abs(method["credit"] - (counts["agree"] + counts["tie"] / 2) / group["strict_pairs"]) < 1e-12
assert a["screen"]["status"] == "fail"
assert a["screen"]["checks"]["same_generator_direct_not_below_cwr"] is False
print("Published counts, pair credits and independent recount agree.")
