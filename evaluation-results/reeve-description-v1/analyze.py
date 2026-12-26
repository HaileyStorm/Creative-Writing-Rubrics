"""Evaluate frozen description scores against explicit and inferred classes."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from freeze import project


def labels(path, scores, infer):
    groups = {}
    counts = Counter()
    for i,line in enumerate(Path(path).read_bytes().splitlines()):
        row = json.loads(line)
        key = " ".join(row["text"].casefold().split())
        _, votes = groups.setdefault(key,(i,set()))
        label, answer = row["label"], row["answer"]
        counts[answer+"_"+label] += 1
        if answer == "accept" or infer:
            votes.add((label == "desc") == (answer == "accept"))
    selected = {}
    for i,votes in groups.values():
        if len(votes) != 1:
            counts["conflict" if votes else "no_label"] += 1
        elif i not in scores:
            counts["unmatched"] += 1
        else:
            selected[i], = votes
    return selected, counts


def measure(scores, selected, matched):
    ids = sorted(selected)
    y = np.array([selected[i] for i in ids], dtype=bool)
    blocks = np.array(ids)*20//1066
    a,b = np.nonzero(y[:,None] & ~y[None,:])
    if matched:
        lengths = np.array([scores[i]["length"] for i in ids])
        keep = lengths[a] == lengths[b]
        a,b = a[keep],b[keep]
    if not len(a):
        return dict(pairs=0)
    sample = np.vstack([np.ones(20),np.random.default_rng(20190521).multinomial(20,[.05]*20,4000),
                        1-np.eye(20)])
    def total(v):
        cell = np.zeros((20,20))
        np.add.at(cell,(blocks[a],blocks[b]),v)
        return np.einsum("bi,ij,bj->b",sample,cell,sample)
    denom = total(1)
    def interval(x):
        valid = x[1:4001][denom[1:4001]>0]
        omit = x[4001:][denom[4001:]>0]
        return dict(point=float(x[0]),ci95=np.percentile(valid,[2.5,97.5]).tolist(),
                    undefined=4000-len(valid),omit=[float(omit.min()),float(omit.max())])
    methods = {}
    rates = {}
    for k in scores[ids[0]]:
        values = [scores[i][k] for i in ids]
        ranks = {v:i for i,v in enumerate(sorted(set(values)))}
        x = np.array([ranks[v] for v in values])
        sign = np.sign(x[a]-x[b])
        with np.errstate(invalid="ignore"):
            rates[k] = .5+.5*total(sign)/denom
        row = dict(credit=interval(rates[k]),counts=[int(sum(sign==n)) for n in (1,0,-1)])
        if not matched:
            budget = (len(ids)+9)//10
            cutoff = sorted(x,reverse=True)[budget-1]
            fraction = (budget-int(sum(x>cutoff)))/int(sum(x==cutoff))
            row.update(top_budget=budget,precision=float((sum(y[x>cutoff])+fraction*sum(y[x==cutoff]))/budget),
                       distinct=len(ranks))
            if k in ("peak","cluster"):
                row.update(floor=values.count(0),ceiling=values.count(5 if k=="peak" else 15))
        methods[k] = row
    for k,v in rates.items():
        methods[k]["cluster_minus"] = interval(rates["cluster"]-v)
    return dict(pairs=len(a),positive=len(set(a)),negative=len(set(b)),methods=methods)


def analyze(path, norms):
    scores, pins = project(path,norms)
    if pins != json.loads(Path(__file__).with_name("manifest.json").read_bytes()):
        raise ValueError("Different predictions")
    out = {}
    for name in ("accepted","inferred"):
        selected, counts = labels(path,scores,name=="inferred")
        support = {key: [sum(y == target and i*20//1066 == n for i,y in selected.items())
                         for n in range(20)] for key,target in (("desc",True),("notdesc",False))}
        out[name] = dict(coverage=counts, file_blocks=support, all=measure(scores,selected,False),
                         matched=measure(scores,selected,True))
    m = out["accepted"]["matched"]
    out["passed"] = (m["pairs"] >= 100 and min(m["positive"],m["negative"]) >= 50
        and m["methods"]["cluster"]["credit"]["point"] >= .65
        and all(m["methods"][k]["cluster_minus"]["point"] >= .03 and
                m["methods"][k]["cluster_minus"]["ci95"][0] > 0 for k in ("peak","sensory"))
        and out["accepted"]["all"]["methods"]["length"]["cluster_minus"]["point"] > 0)
    return out


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]),sort_keys=True,indent=2,allow_nan=False))
