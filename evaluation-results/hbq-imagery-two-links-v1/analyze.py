"""Recount a complete score projection after local receipt verification."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

from design import SCHEMAS, canonical, digest, plan

PLAN = "6811bd2d855fe23c87bacefe8fe59ec18a20cd9b22f587dc123fb3117c9fa070"
BITS = (0, 1)


def decode(data):
    frozen = plan()
    if data["plan"] != PLAN or digest(canonical(frozen)) != PLAN:
        raise ValueError("Design differs")
    rows = {}
    for row, job in zip(data["rows"], frozen["schedule"], strict=True):
        if row["slot"] != job["slot"] or row["prompt_sha256"] != job["prompt_sha256"]:
            raise ValueError("Schedule differs")
        t, b, q, i, a, arm = row["slot"]
        s = row["scores"].copy()
        if (set(s) != set(SCHEMAS[arm]["required"]) - {"quote", "reason"}
                or any(type(x) is not int or not 0 <= x <= 3 for x in s.values())):
            raise ValueError("Invalid scores")
        if arm == "two":
            s["role"] = max(s["answer"], s["action"])
        rows[arm,b,i,int(i == q),int(i == a),t] = s
    if len(rows) != 64:
        raise ValueError("Incomplete panel")
    return rows


def profile(pairs):
    return dict(floor=[x.count(0) for x in zip(*pairs)],
                ceiling=[x.count(3) for x in zip(*pairs)],
                unchanged=sum(a == b for a,b in pairs),
                mean_absolute_drift=sum(abs(a-b) for a,b in pairs)/len(pairs))


def compare(pos, neg):
    directions = [(a > b)-(a < b) for a,b in zip(pos, neg, strict=True)]
    a,b = directions
    if a == b:
        return {1:"win", -1:"loss", 0:"tied_twice"}[a]
    return "flip" if a*b < 0 else "tied_once"


def analyze(data):
    rows = decode(data)
    results = {}
    for arm in SCHEMAS:
        scores = {key:[] for key in rows[arm,0,0,0,0,0]}
        images, contrasts, attribution = [], Counter(), []
        separate = {k:Counter() for k in ("answer", "action")}
        changes = Counter()
        for b,i in product(BITS, repeat=2):
            pairs = {}
            for q,a in product(BITS, repeat=2):
                for key in scores:
                    x = [rows[arm,b,i,q,a,t][key] for t in BITS]
                    pairs[q,a,key] = x
                    scores[key].append(x)
            overall = all((v >= 2) == bool(q or a) for q,a in product(BITS, repeat=2)
                          for v in pairs[q,a,"role"])
            images.append(dict(setting=b, image=i, overall=overall,
                               rejects_neither=max(pairs[0,0,"role"]) < 2))
            for q,a in ((1,0),(0,1)):
                contrasts[compare(pairs[q,a,"role"], pairs[0,0,"role"])] += 1
            if arm == "two":
                ok = True
                for key in separate:
                    for fixed in BITS:
                        x,y = ((1,fixed), (0,fixed)) if key == "answer" else ((fixed,1), (fixed,0))
                        pos,neg = pairs[(*x,key)], pairs[(*y,key)]
                        ok &= min(pos) >= 2 and max(neg) < 2
                        separate[key][compare(pos,neg)] += 1
                        other = "action" if key == "answer" else "answer"
                        changes[other] += sum((u >= 2) != (v >= 2) for u,v in
                                              zip(pairs[(*x,other)], pairs[(*y,other)]))
                attribution.append(ok)
                images[-1]["attribution"] = ok
        result = dict(images=images, overall=sum(x["overall"] for x in images),
                      contrasts=contrasts, scores={k:profile(v) for k,v in scores.items()})
        if arm == "two":
            result.update(attribution=sum(attribution), separate=separate,
                          unrelated_threshold_changes=changes)
        results[arm] = result
    two, bridge = results["two"], results["bridge"]
    gains = [x["overall"] - y["overall"] for x,y in zip(two["images"], bridge["images"])]
    results["omit_one_gain_counts"] = [sum(gains)-g for g in gains]
    passed = (two["attribution"] >= 3 and sum(gains) >= 1
              and all(x["rejects_neither"] for x in two["images"]))
    results["decision"] = "advance for testing" if passed else "do not advance"
    return results


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), sort_keys=True, indent=2))
