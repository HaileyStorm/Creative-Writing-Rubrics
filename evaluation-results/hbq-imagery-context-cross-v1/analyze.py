"""Recount the public synthetic context contrast from admitted scores."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys

from design import canonical, digest, plan


def analyze(data):
    design = plan()
    if digest(canonical(design)) != data["plan"]:
        raise ValueError("Plan mismatch")
    table = {}
    for row, spec in zip(data["rows"], design["slots"], strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Unexpected condition")
        if any(type(row[k]) != int or not 0 <= row[k] <= 3 for k in ("clarity", "use")):
            raise ValueError("Invalid score")
        table[tuple(row["slot"])] = row

    def pair(b, i, t, axis):
        return [table[b,i,j,t][axis] for j in (i,1-i)]

    cells = [(b,i) for b in range(3) for i in range(2)]
    passes = [(b,i) for b,i in cells
              if all(pair(b,i,t,"use")[0] > pair(b,i,t,"use")[1]
                     and len(set(pair(b,i,t,"clarity"))) == 1 for t in (0,1))]
    result = dict(passing=passes, advance=len(passes) >= 5 and len({b for b,i in passes}) == 3)
    for axis in ("clarity", "use"):
        gaps = [[a-c for t in (0,1) for a,c in [pair(b,i,t,axis)]] for b,i in cells]
        flat = [d for row in gaps for d in row]
        scores = [[table[b,i,j,t][axis] for t in (0,1)] for b,i in cells for j in (0,1)]
        ranks = Counter()
        for (a,b),(c,d) in combinations(scores,2):
            u,v = a-c,b-d
            ranks["same" if u*v > 0 else "reversed" if u*v < 0 else
                  "became_tied" if u else "tie_broken" if v else "tied_twice"] += 1
        result[axis] = dict(gaps=gaps, mean=sum(flat)/12,
                            higher=sum(d > 0 for d in flat), lower=sum(d < 0 for d in flat),
                            tied=flat.count(0),
                            omit_block=[sum(d for (b,i),row in zip(cells,gaps)
                                            if b != skip for d in row)/8 for skip in range(3)],
                            counts=[Counter(x[t] for x in scores) for t in (0,1)],
                            unchanged=sum(a == b for a,b in scores),
                            drift=sum(abs(a-b) for a,b in scores)/12, ranks=ranks)
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), indent=2))
