"""Recount all planned contrasts on the public synthetic score projection."""
from collections import Counter
from itertools import product
import json
from pathlib import Path

from design import SCHEMAS, canonical, digest, packets, plan


def read(data):
    if data["plan"] != digest(canonical(plan())):
        raise ValueError("Different design")
    scores = {}
    for r, (spec, _, poem) in zip(data["rows"], packets(), strict=True):
        if r["slot"] != spec["slot"] or r["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Unmatched slot or prompt")
        value = r["result"]
        if value["quote"] != poem.splitlines()[2]:
            raise ValueError("Not the target line")
        for k in ("vivid", "role"):
            if type(value[k]) is not int or not 0 <= value[k] <= 3:
                raise ValueError("Invalid response")
        scores[tuple(r["slot"])] = value
    if len(scores) != 48:
        raise ValueError("Incomplete panel")
    return scores


def contrast(pairs):
    signs = Counter()
    for a,b in pairs:
        signs["".join("+" if v>0 else "-" if v<0 else "=" for v in (a,b))] += 1
    return dict(gaps=pairs, transitions=signs, positive_twice=signs["++"])


def arm(scores, method):
    cells = list(product(range(2), repeat=2))
    def pair(b, c, i, d, j, axis="role"):
        return [scores[t,b,c,i,method][axis] - scores[t,b,d,j,method][axis] for t in (0,1)]

    out = dict(
        fixed_context=contrast([pair(b,c,c,c,1-c) for b,c in cells]),
        fixed_feature=contrast([pair(b,i,i,1-i,i) for b,i in cells]),
        role_vs_plain=contrast([pair(b,c,c,c,2) for b,c in cells]),
        vivid_vs_plain=contrast([pair(b,c,i,c,2,"vivid") for b,c in cells for i in (c,1-c)]),
        weakest_intended=min(scores[t,b,c,c,method]["role"] for t in (0,1) for b,c in cells))

    for axis in ("vivid","role"):
        readings = [[scores[t,b,c,i,method][axis] for t in (0,1)] for b,c in cells for i in range(3)]
        drift = [abs(a-b) for a,b in readings]
        out[axis] = dict(counts=[[list(xs).count(k) for k in range(4)] for xs in zip(*readings)],
                         equal=drift.count(0), mean_drift=sum(drift)/len(drift), max_drift=max(drift))
    return out


def analyze(data):
    scores = read(data)
    arms = {key:arm(scores,key) for key in SCHEMAS}
    b = arms["bridge"]
    wins = b["fixed_context"]["positive_twice"]
    passed = (wins >= 3 and wins > arms["remove"]["fixed_context"]["positive_twice"]
              and b["vivid_vs_plain"]["positive_twice"] >= 6 and b["weakest_intended"] >= 2)
    return dict(arms=arms, advance=passed)


if __name__ == "__main__":
    saved = json.loads(Path(__file__).with_name("results.json").read_bytes())
    print(json.dumps(analyze(saved), sort_keys=True, indent=2))
