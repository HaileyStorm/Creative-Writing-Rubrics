"""Recount projected synthetic scores. Native receipt validation is separate."""
from collections import Counter
import json

from design import HERE, SCHEMAS, canonical, digest, packets, plan


def analyze(data):
    if data["plan"] != digest(canonical(plan())):
        raise ValueError("Different plan")
    scores = {}
    for row, (job, _, poem) in zip(data["rows"], packets(), strict=True):
        result = row["result"]
        if (row["slot"] != job["slot"] or row["prompt_sha256"] != job["prompt_sha256"]
                or result["quote"] != poem.splitlines()[2]
                or any(type(result[k]) is not int or not 0 <= result[k] <= 3
                       for k in ("vivid", "role"))):
            raise ValueError("Invalid projection")
        scores[tuple(row["slot"])] = result
    out = {}
    for arm in SCHEMAS:
        counts, summary, gaps = Counter(), {}, []
        for field, contrasts in [("vivid", [(0, 1), (2, 1)]),
                                 ("role", [(0, 1), (0, 2), (3, 1), (3, 2)])]:
            panels = [[scores[t, b, i, arm][field] for b in range(2) for i in range(4)]
                      for t in range(2)]
            for start in (0, 4):
                for i, j in contrasts:
                    x, y = [p[start+i] - p[start+j] for p in panels]
                    label = ("intended" if min(x, y) > 0 else "opposite" if max(x, y) < 0
                             else "flip" if x*y < 0 else "tie_twice" if x == y else "tie_once")
                    counts[label] += 1
                if field == "role":
                    gaps.append([p[start+3]-p[start] for p in panels])
            summary[field] = dict(scores=panels, floor=[p.count(0) for p in panels],
                                  ceiling=[p.count(3) for p in panels],
                                  mean_absolute_drift=sum(abs(a-b) for a,b in zip(*panels))/8)
        out[arm] = dict(summary, short_minus_long=gaps, contrasts=dict(counts))
    return out


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads((HERE / "results.json").read_bytes())), indent=2))
