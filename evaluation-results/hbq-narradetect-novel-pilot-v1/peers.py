"""Compare model orders with independent coder directions on the opened pilot."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import mean
import csv
import json
import sys

from bounds import FREEZE, panel
from recount import CODERS, DIMENSIONS, SOURCE_SHA


def sign(x):
    return (x > 0) - (x < 0)


def summarize(slots, methods):
    def stats(rows):
        scores = {k:mean((1 + x[k])/2 for x in rows) for k in methods}
        return scores | {k+"_minus_peers":scores[k]-scores["peers"]
                         for k in methods if k != "peers"}

    if not slots:
        return {"slots":0}
    by_passage = []
    passages = {i for row in slots for i in row["pair"]}
    for i in passages:
        kept = [row for row in slots if i not in row["pair"]]
        if kept:
            by_passage.append(stats(kept))
    return dict(slots=len(slots), passages=len(passages),
                coder_counts=sorted(Counter(row["coder"] for row in slots).values()),
                pairs=len({row["pair"] for row in slots}),
                outcomes={k:dict(Counter({1:"right",0:"tie",-1:"wrong"}[x[k]] for x in slots))
                          for k in methods},
                estimates={k:dict(point=v, omit_passage=[min(s[k] for s in by_passage),
                               max(s[k] for s in by_passage)] if by_passage else None)
                           for k,v in stats(slots).items()},
                undefined_omissions=len(passages)-len(by_passage))


def measure(rows, refs, lengths, dim):
    slots, support, orders = [], Counter(), Counter()
    for (i,a),(j,b) in combinations(enumerate(rows),2):
        if a["genre"] != b["genre"]:
            continue
        gaps = {}
        for c in CODERS:
            x,y = [refs[t["source_id"]][c][dim] for t in (a,b)]
            if x not in (None,3) and y not in (None,3):
                gaps[c] = x-y
        directions = {sign(g) for g in gaps.values()} - {0}
        if not directions:
            orders["no_strict"] += 1
        elif len(directions) == 2:
            orders["opposed"] += 1
        elif sum(g!=0 for g in gaps.values()) == 1:
            orders["one_strict"] += 1
        else:
            orders["multiple_same"] += 1
        direct = [t["direct"][dim] for t in (a,b)]
        cwr = [t["cwr"][dim] for t in (a,b)]
        for c,g in gaps.items():
            if not g:
                continue
            peers = [v for other,v in gaps.items() if other != c]
            support[len(peers)] += 1
            if not peers:
                continue
            truth = sign(g)
            row = dict(pair=(i,j), coder=c, peers=truth*sign(sum(peers)), others=len(peers),
                       words=truth*sign(lengths[a["source_id"]]-lengths[b["source_id"]]))
            if 3 not in direct:
                row["direct"] = truth*sign(direct[0]-direct[1])
            if set(cwr) <= {"YES","NO"}:
                row["cwr"] = truth*((cwr[0]=="YES")-(cwr[1]=="YES"))
            slots.append(row)
    common = [v for v in slots if "direct" in v and "cwr" in v]
    supported = [v for v in slots if v["peers"] == 1 and "direct" in v]
    methods = ("peers","words","direct","cwr")
    return dict(peer_support={str(k):support[k] for k in (0,1,2)}, pair_orders=orders,
                all_peers=summarize(slots,methods[:2]),
                direct_available=summarize([v for v in slots if "direct" in v],methods[:3]),
                common=summarize(common,methods),
                peer_supported_direct=summarize(supported,methods[:3]),
                peer_supported_common=summarize([v for v in supported if "cwr" in v],methods),
                two_peers_common=summarize([v for v in common if v["others"]==2],methods))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    rows, refs = panel(root)
    lengths = {}
    with (root/"NarraDetect_Scalar_AllModels.original.csv").open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            if row["ID"] in refs:
                lengths[row["ID"]] = len(row["TEXT"].split())
    result = {d:measure(rows,refs,lengths,d) for d in DIMENSIONS}
    print(json.dumps(dict(source=SOURCE_SHA,freeze=FREEZE,dimensions=result),
                     sort_keys=True,indent=2,allow_nan=False))
