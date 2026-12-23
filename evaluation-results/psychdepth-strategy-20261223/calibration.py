"""Compare frozen score projections on held-out premises, with deletion refits."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import sys

import analyze as prior
from facets import FACETS, LOADER

METHODS = ("mean", "median", "cwr", "balanced", "pooled", "effect", "pds", "words")


def mean(xs):
    xs = list(xs)
    return sum(xs, F()) / len(xs)


def panel(root):
    prior.read(Path(prior.__file__), LOADER)
    groups = list(prior.load(root).values())
    base = root / "psychdepth-practical-20261208"
    inv = json.loads(prior.read(base/"verified-predictions/manifest-known-through-061.json", prior.INVENTORY))
    pins = {r["case"]:r["sha256"] for r in inv["records"]}
    assessed = 0
    for group in groups:
        for r in group:
            case = "case-%03d" % r["case"]
            p = json.loads(prior.read(base/"verified-predictions"/(case+".json"), pins[r["case"]]))
            score = json.loads(prior.read(base/case/"cwr-run/score.json", p["cwr_local_replay"]["score_sha256"]))
            bank = {q["question_id"]:q["verdict"] for d in score["domains"] for q in d["questions"]}
            parts = []
            for module, keys in FACETS.items():
                states = Counter(bank[module+"."+k] for k in keys)
                parts.append((states["YES"], states["YES"]+states["NO"]))
            n = sum(total for _,total in parts)
            assessed += n
            r["balanced"] = mean(F(y,total) for y,total in parts)
            r["pooled"] = F(sum(y for y,_ in parts),n)
    if (len(groups), sum(map(len,groups)), assessed) != (10,51,571):
        raise ValueError("Changed cohort or answer coverage")
    return groups


def fit(training, test, key):
    # Each training premise has total weight one.
    data = [(r,F(1,len(group))) for group in training for r in group]
    if key == "median":
        remaining = F(len(training),2)
        for r,w in sorted(data, key=lambda p:p[0]["target"]):
            remaining -= w
            if remaining <= 0:
                return [r["target"]]*len(test), None
    y = mean(mean(r["target"] for r in g) for g in training)
    if key == "mean":
        return [y]*len(test), None
    x = mean(mean(r[key] for r in g) for g in training)
    var = sum(w*(r[key]-x)**2 for r,w in data)
    cov = sum(w*(r[key]-x)*(r["target"]-y) for r,w in data)
    slope = max(F(),cov/var) if var else F()
    return [min(F(5),max(F(1),y+slope*(r[key]-x))) for r in test], slope == 0


def run(groups, drop_reader=None):
    folds = [[dict(r, target=mean(v for j,v in enumerate(r["labels"]) if j!=drop_reader))
              for r in group] for group in groups]
    results = {}
    baseline = []
    for key in METHODS:
        errors, squared, credits, rank, zero = [], [], [], F(), 0
        ties = Counter()
        bins = defaultdict(list)
        middle = []
        for k,g in enumerate(folds):
            values, flat = fit(folds[:k]+folds[k+1:],g,key)
            zero += int(bool(flat))
            delta = [v-r["target"] for v,r in zip(values,g,strict=True)]
            errors.append(mean(map(abs,delta)))
            squared.append(mean(e*e for e in delta))
            for r,v in zip(g,values):
                bins[min(4,int(v))].append((v,r["target"],F(1,len(g))))
                if 2 <= r["target"] < 4:
                    middle.append((v-r["target"],F(1,len(g))))
                ties["floor"] += int(v==1)
                ties["ceiling"] += int(v==5)
            within = []
            for i,j in combinations(range(len(g)),2):
                d = prior.sign(values[i],values[j])
                h = prior.sign(g[i]["target"],g[j]["target"])
                ties["model"] += int(d==0)
                ties["human"] += int(h==0)
                rank += F(1+d*h,2)
                within.append(mean(F(1+d*prior.sign(a,b),2)
                                   for u,(a,b) in enumerate(zip(g[i]["labels"],g[j]["labels"]))
                                   if u!=drop_reader))
            credits.append(mean(within))
        if key=="mean":
            baseline = errors
        gap = [prior.sign(x,y) for x,y in zip(errors,baseline)]
        results[key] = dict(mae=float(mean(errors)), mse=float(mean(squared)), flat=zero if key not in METHODS[:2] else None,
                            vs_mean=[gap.count(i) for i in (-1,0,1)], pair_points=float(rank),
                            reader_credit=float(mean(credits)), counts=dict(ties),
                            middle_count=len(middle),
                            middle_mae=float(sum(abs(e)*w for e,w in middle)/sum(w for e,w in middle)),
                            calibration={k:dict(n=len(v), estimate=float(sum(a*w for a,b,w in v)/sum(w for a,b,w in v)),
                                                target=float(sum(b*w for a,b,w in v)/sum(w for a,b,w in v)))
                                         for k,v in sorted(bins.items())})
    return results


def analyze(groups):
    result = run(groups)
    if (result["cwr"]["pair_points"],result["cwr"]["counts"]["model"],
        result["cwr"]["vs_mean"],result["cwr"]["flat"]) != (58.5,6,[4,1,5],1):
        raise ValueError("Original calibration did not reproduce")
    for label, refits in (
        ("omit_premise",[run(groups[:k]+groups[k+1:]) for k in range(len(groups))]),
        ("omit_reader",[run(groups,j) for j in range(5)]),
    ):
        for method in METHODS:
            result[method][label] = {}
            for base in ("mean","median","cwr","words","pds"):
                gaps = [d[method]["mae"]-d[base]["mae"] for d in refits]
                result[method][label][base] = [min(gaps), max(gaps)]
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(panel(Path(sys.argv[1]))), indent=2, sort_keys=True))
