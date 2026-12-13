"""Independent interval/tie recount; compares aggregates without emitting cases."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json
import sys


def read(file, pin=None):
    raw = Path(file).read_bytes()
    if pin is not None and sha256(raw).hexdigest() != pin:
        raise ValueError("Recount input changed")
    return json.loads(raw, parse_float=F)


def recount(freeze, reference):
    ratings = {r["model_label"]+":"+r["group_key_sha256"]: r["scores"] for r in reference["records"]}
    groups = defaultdict(list)
    for row in freeze["cases"]:
        scores = ratings[row["model_label"]+":"+row["group_key_sha256"]]
        groups[row["group_key_sha256"]].append((sum(scores,F()) / len(scores), row["cwr"], row["direct"]))
    result = []
    for g in groups.values():
        g.sort(key=lambda r:r[0])
        fixed = direct = n = 0
        links = defaultdict(list)
        # With reference sorted, a lower-to-higher prediction earns 2,
        # equality earns 1. Missing as left prefers falling below each
        # observed threshold; missing as right prefers above it.
        for i, (want, value, d) in enumerate(g):
            for higher, v2, d2 in g[i+1:]:
                if higher == want:
                    continue
                n += 1
                direct += (d <= d2) + (d < d2)
                if value is None:
                    links[v2].append(-1)
                elif v2 is None:
                    links[value].append(1)
                else:
                    fixed += (value <= v2) + (value < v2)
        # Sweep score from 0 upward. For an interior threshold, at
        # equality each crossing changes by one half-credit; moving just
        # above changes by another. Out-of-range sides are excluded.
        points = sorted(set(links) | {0,100})
        running = 2 * sum(t < 0 for k,v in links.items() for t in v)
        scores = []
        for p in points:
            step = sum(links[p])
            scores.append(running + step)
            running += 2 * step
            if p < 100:
                scores.append(running)
        result.append((n, direct, fixed+min(scores), fixed+max(scores)))
    return result


def main():
    freeze, reference, out = sys.argv[1:]
    report = read(out)
    rows = recount(read(freeze, report["prediction_freeze_sha256"]),
                   read(reference, report["selected_reference_projection_sha256"]))
    assert len(rows) == 5 and sum(r[0] for r in rows) == 46
    for name, equal in (("equal_opening",True),("pooled_pairs",False)):
        def estimate(column):
            if equal:
                return sum(F(r[column], 2*r[0]) for r in rows)/len(rows)
            return F(sum(r[column] for r in rows), 2*sum(r[0] for r in rows))
        obs = report["comparison"][name]["matched_all_46_strict_pairs"]
        d, lo, hi = map(estimate,(1,2,3))
        assert F(obs["direct"]["exact"]) == d
        assert [F(s["exact"]) for s in obs["cwr_range"]] == [lo,hi]
        assert [F(s["exact"]) for s in obs["cwr_minus_direct_range"]] == [lo-d,hi-d]
    print("Independent half-credit threshold sweep reproduced both exact same-46-pair intervals and direct scores.")


if __name__ == "__main__":
    main()
