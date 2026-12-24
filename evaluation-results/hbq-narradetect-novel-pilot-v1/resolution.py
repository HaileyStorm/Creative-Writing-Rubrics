"""Upper limits on excerpt ordering credit, not fitted scoring rules."""
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys

from bounds import FREEZE, panel, score, twice
from recount import CODERS, DIMENSIONS, GENRES, SOURCE_SHA


def best(pairs, levels):
    # Half credit for a tie. Refining ties in random order preserves expected
    # credit, so some strict ordering attains the unrestricted maximum.
    assignments = permutations(range(6)) if levels == 6 else product(range(levels), repeat=6)
    return max(sum(1 + (v[a] > v[b]) - (v[a] < v[b]) for a,b in pairs)
               for v in assignments)


def measure(rows, refs, dim, direct_only):
    totals = {k:0 for k in (2,3,4,6)}
    frontier = {0:0}
    n = points = missing = 0
    for genre in GENRES:
        subset = [x for x in rows if x["genre"] == genre]
        if len(subset) != 6:
            raise ValueError("Expected six excerpts per genre")
        direct = [x["direct"][dim] if x["direct"][dim] != 3 else None for x in subset]
        pairs = []
        for i,j in combinations(range(6),2):
            if direct_only and None in (direct[i], direct[j]):
                continue
            for coder in CODERS:
                x,y = (refs[subset[k]["source_id"]][coder][dim] for k in (i,j))
                if x in (None,3) or y in (None,3) or x == y:
                    continue
                pairs.append((i,j) if x > y else (j,i))
        n += len(pairs)
        observed = score(direct, pairs)
        points += twice(observed)
        missing += observed["missing"]
        for k in totals:
            totals[k] += best(pairs,k)
        fixed = [{"YES":1,"NO":0,"CANNOT_ASSESS":None}[x["cwr"][dim]] for x in subset]
        local = {}
        for values in product((0,1),repeat=6):
            changes = sum(x is not None and x != y for x,y in zip(fixed,values))
            local[changes] = max(local.get(changes,0), twice(score(values,pairs)))
        combined = {}
        for a,x in frontier.items():
            for b,y in local.items():
                combined[a+b] = max(combined.get(a+b,0),x+y)
        frontier = combined
    if max(frontier.values()) != totals[2]:
        raise ValueError("Binary maximum differs")
    return dict(strict=n, direct_missing=missing, direct_credit=points/(2*n) if not missing else None,
                best_fixed_binary=frontier[0]/(2*n),
                minimum_changes_to_binary_max=min(k for k,v in frontier.items() if v==totals[2]),
                minimum_changes_to_direct=None if missing or points>totals[2] else
                    min(k for k,v in frontier.items() if v>=points),
                max_credit={str(k):v/(2*n) for k,v in totals.items()},
                max_half_points={str(k):v for k,v in totals.items()})


if __name__ == "__main__":
    rows, refs = panel(Path(sys.argv[1]))
    results = {d:{key:measure(rows,refs,d,flag) for key,flag in
                  (("all_strict",False),("direct_available",True))} for d in DIMENSIONS}
    print(json.dumps(dict(dimensions=results,freeze=FREEZE,source=SOURCE_SHA),
                     sort_keys=True,indent=2,allow_nan=False))
