"""Public score recount; does not authenticate native sessions."""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys

from design import canonical, digest, plan


def changes(scores):
    ranks = Counter()
    for (a,b), (c,d) in combinations(scores, 2):
        u,v = a-c, b-d
        ranks["same" if u*v > 0 else "reversed" if u*v < 0 else
              "became_tied" if u else "tie_broken" if v else "tied_twice"] += 1
    return dict(ranks=ranks, counts=[Counter(row[t] for row in scores) for t in (0,1)],
                unchanged=sum(a == b for a,b in scores),
                drift=sum(abs(a-b) for a,b in scores)/len(scores))


def summarize(gaps):
    flat = [v for row in gaps for v in row]
    return dict(gaps=gaps, higher=sum(v > 0 for v in flat), lower=sum(v < 0 for v in flat),
                tied=flat.count(0), mean=sum(flat)/len(flat),
                omit_block=[sum(sum(row) for i,row in enumerate(gaps) if i//2 != block)/16
                            for block in range(3)])


def analyze(data):
    design = plan()
    if digest(canonical(design)) != data["plan"]:
        raise ValueError("Plan mismatch")
    table = {}
    for row,spec in zip(data["rows"], design["slots"], strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Condition mismatch")
        if any(type(row[k]) is not int or not 0 <= row[k] <= 3 for k in ("clarity","use")):
            raise ValueError("Invalid score")
        table[tuple(row["slot"])] = row

    objects = list(product(range(3),range(2)))
    out = {}
    for axis in ("clarity","use"):
        detail, ending = [], []
        for b,i in objects:
            detail.append([table[b,i,j,1,t][axis] - table[b,i,j,0,t][axis]
                           for j,t in product((i,1-i),range(2))])
            ending.append([table[b,i,i,d,t][axis] - table[b,i,1-i,d,t][axis]
                           for d,t in product(range(2),repeat=2)])
        scores = [[table[b,i,j,d,t][axis] for t in (0,1)]
                  for b,i in objects for j,d in product(range(2),repeat=2)]
        out[axis] = dict(detail=summarize(detail), ending=summarize(ending), **changes(scores))

    tests = [[min(c) > 0, min(u) > 0, not any(e)] for c,u,e in zip(
        out["clarity"]["detail"]["gaps"], out["use"]["ending"]["gaps"],
        out["clarity"]["ending"]["gaps"], strict=True)]
    passed = [o for o,test in zip(objects,tests) if all(test)]
    out.update(tests=tests, passing=passed,
               advance=len(passed) >= 5 and len({b for b,i in passed}) == 3)
    return out


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), indent=2))
