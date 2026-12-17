"""Recount earlier saved imagery predictions on all available poem pairs."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
OLD = Path(r"C:\Users\Haile\.codex\visualizations\2026\11\03\01a1a2a6-4320-7242-9fdc-0646e9ff6e1a\poetry-imagery-confidence-20261215\analyze.py")
OLD_SHA = "a7f35e86683c0fcf31da28f873ef20f40ab8f6ffd5f15f885c9f50be4bc8a31f"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-analyzer", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    old = args.prior_analyzer.resolve(strict=True)
    source = old.read_bytes()
    if sha256(source).hexdigest() != OLD_SHA:
        raise ValueError("Earlier analysis changed")
    text = source.decode("utf8")
    cut = "rows=[]; counts=Counter();scalars={'canonical':[],'projection':[],'direct':[]}"
    if text.count(cut) != 1:
        raise ValueError("Earlier projection seam differs")
    # Reuse the saved analyzer's exact source/hash and score checks without its output write.
    ns = {"__file__": str(old), "__name__": "existing_projection"}
    exec(compile(text.split(cut)[0], str(old), "exec"), ns)
    projection, canonical, by, refs = (ns[k] for k in ("projection", "canonical", "by", "reference"))
    cases = sorted(projection)
    if len(cases) != 26 or set(cases) != set(canonical):
        raise ValueError("Earlier case membership differs")
    metadata = {r["case"]: r for r in ns["prep"]["cases"]}
    rows = []
    for case in cases:
        r = refs[case]["mean_exact"]
        direct = by[("direct", case, None)]["rating"]
        if r is None or direct is None:
            raise ValueError("Incomplete comparison")
        rows.append({"reader": Fraction(r), "projection": projection[case], "canonical": canonical[case],
                     "direct": Fraction(direct), "type": metadata[case]["type_private"], "block": metadata[case]["block"]})
    def sign(a,b): return (a>b)-(a<b)
    pairs=[]; reader_ties=0
    for i,j in combinations(range(len(rows)),2):
        truth=sign(rows[i]["reader"],rows[j]["reader"])
        if not truth:
            reader_ties+=1
            continue
        pairs.append((i,j,{m:1+truth*sign(rows[i][m],rows[j][m]) for m in ("canonical","projection","direct")}))
    counts={m:Counter(p[2][m] for p in pairs) for m in ("canonical","projection","direct")}
    methods={m:{"agree":c[2],"tie":c[1],"oppose":c[0],
                "credit":float(Fraction(2*c[2]+c[1],2*len(pairs))) if pairs else None} for m,c in counts.items()}
    subsets={}
    for label, predicate in (("same_type", lambda a,b: a["type"] == b["type"]),
                             ("different_type", lambda a,b: a["type"] != b["type"]),
                             ("same_type_and_block", lambda a,b: (a["type"],a["block"]) == (b["type"],b["block"]))):
        subset=[credit for i,j,credit in pairs if predicate(rows[i],rows[j])]
        subsets[label]={"strict_pairs":len(subset),"credit":{m:float(Fraction(sum(x[m] for x in subset),2*len(subset))) if subset else None
                                                         for m in ("canonical","projection","direct")}}
    rng=Random(20261217); draws={m:[] for m in ("canonical","direct")}
    for _ in range(4000):
        mult=Counter(rng.randrange(len(rows)) for _ in rows)
        total=sum(mult[i]*mult[j] for i,j,_ in pairs)
        if total:
            for m in draws:
                draws[m].append(Fraction(sum(mult[i]*mult[j]*(credit["projection"]-credit[m]) for i,j,credit in pairs),2*total))
    intervals={}
    for m,values in draws.items():
        values.sort(); intervals[m]=[float(values[int((len(values)-1)*p)]) for p in (.025,.975)] if values else None
    result={"policy":"earlier_poetry_confidence_all_pairs_v2","source_sha256":OLD_SHA,
            "analyzer_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),"cases":len(rows),
            "planned_pairs":len(rows)*(len(rows)-1)//2,"reader_ties":reader_ties,"strict_pairs":len(pairs),
            "methods":methods,"subsets":subsets,"distinct_confidence_values":len(set(projection.values())),
            "bootstrap":{"seed":20261217,"replicates":4000,"valid":len(draws["direct"]),
                         "projection_minus_percentile_95":intervals,"scope":"Poems resampled; reader means fixed."},
            "limits":["Post-hoc all-pairs analysis on an already exposed, selected cohort.",
                      "Poems and readers recur; bootstrap does not resample readers.",
                      "Self-reported confidence is not calibrated or a validated replacement score."]}
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with args.output.open('xb') as f:f.write(raw)
    print('sha256',sha256(raw).hexdigest(),'strict pairs',len(pairs),'reader ties',reader_ties)
    print(json.dumps(methods,sort_keys=True));print('subsets',json.dumps(subsets,sort_keys=True));print('intervals',intervals)

if __name__ == '__main__':
    main()
