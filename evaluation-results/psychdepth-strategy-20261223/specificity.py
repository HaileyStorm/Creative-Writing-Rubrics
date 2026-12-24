"""Do dimension names improve pair agreement over reassigned labels?"""
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import combinations, permutations
import json
from pathlib import Path
import sys

import numpy as np

from analyze import load, read, sign, QUEUE, RATINGS, INVENTORY

DIMS = ("authenticity", "empathy", "engagement", "emotion_provoking", "narrative_complexity")
FILES = {
    "gpt4": ("gpt-4_annotations.csv", "57a9f73f31558a6ac42c9fa471908d01e8125d3d5706c2aedb994200cf529aee"),
    "gpt35": ("gpt-3.5_annotations.csv", "864241376cd881b8c7dc84dd5fb478a6cc26c1bb285552c48b159f9d7d9b1cae"),
}


def panel(root):
    groups = load(root)
    base = root/"psychdepth-practical-20261208"
    meta = json.loads(read(root/"psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json", QUEUE))
    selected = {r["case"] for group in groups.values() for r in group}
    queue = {q["ordinal"]: q for q in meta["entries"] if q["ordinal"] in selected}
    ids = {q["study_id"].encode() for q in queue.values()}
    ratings = defaultdict(dict)
    for line in read(root/"psychdepth-inputs-20261203/human_annotations.csv", RATINGS).splitlines()[1:]:
        cells = line.split(b",")
        if cells[1] in ids:
            ratings[cells[1]][cells[0]] = list(map(int, cells[2:7]))
    author = root/"psychdepth-author-pds-20261214"
    saved = defaultdict(list)
    for method, (name, pin) in FILES.items():
        for row in csv.DictReader(read(author/name, pin).decode("utf-8-sig").splitlines()):
            saved[method, row["story_id"]].append(row)
    inv = json.loads(read(base/"verified-predictions/manifest-known-through-061.json", INVENTORY))
    pins = {r["case"]: r["sha256"] for r in inv["records"]}
    for group in groups.values():
        for item in group:
            n = item["case"]
            q = queue[n]
            h = ratings[q["study_id"].encode()]
            item["human"] = [h[r] for r in sorted(h)]
            if [F(sum(v),5) for v in item["human"]] != item["labels"]:
                raise ValueError("Reader join differs")
            pred = json.loads(read(base/f"verified-predictions/case-{n:03}.json", pins[n]))
            item["adapted_pds"] = [F(pred["pds_components"][d]) for d in DIMS]
            score = json.loads(read(base/f"case-{n:03}/cwr-run/score.json", pred["cwr_local_replay"]["score_sha256"]))
            char, = [v for v in score["domains"] if v["domain_id"] == "character"]
            item["proxy"] = [F(str(char["score"]["observed"]))/F(str(char["nominal_points"])), item["effect"]]
            for method in FILES:
                rows = saved[method, q["story_id"]]
                if sorted(r["participant_id"] for r in rows) != ["0","1","2"] or any(
                        r[k] != q[k] for r in rows for k in ("strategy","model_short")):
                    raise ValueError("Persona join differs")
                item[method] = [sum(F(r[d+"_score"]) for r in rows)/3 for d in DIMS]
    return groups


def measure(groups, method, dims):
    grid = []
    for group in groups.values():
        pairs = []
        for a,b in combinations(group,2):
            gap = (np.array(a["human"]) - np.array(b["human"]))[:,dims]
            if method == "peers":
                model = np.sign(gap.sum(axis=0) - gap)
            else:
                model = np.array([[sign(x,y) for x,y in zip(a[method], b[method], strict=True)]])
            pairs.append((1 + model[:,:,None]*np.sign(gap)[:,None,:])/2)
        grid.append(np.mean(pairs, axis=0))
    matrix = np.array(grid)
    n = len(dims)
    matched = matrix.trace(axis1=2,axis2=3)/n
    other = (matrix.sum(axis=(2,3))/n - matched)/(n-1)
    gap = matched - other
    point = matrix.mean(axis=(0,1))
    rng = np.random.default_rng(20261223)
    p = rng.integers(10,size=(10000,10,1))
    r = rng.integers(5,size=(10000,1,5))
    draws = gap[p,r].mean(axis=(1,2))
    scores = [float(sum(point[i,j] for i,j in enumerate(order))/n) for order in permutations(range(n))]
    return dict(matrix=point.tolist(), matched=float(matched.mean()), off_diagonal=float(other.mean()),
                gap=float(gap.mean()), ci95=np.percentile(draws,[2.5,97.5]).tolist(),
                alternatives=len(scores)-1, better=sum(x>scores[0]+1e-12 for x in scores[1:]),
                equal=sum(abs(x-scores[0])<=1e-12 for x in scores[1:]))


if __name__ == "__main__":
    groups = panel(Path(sys.argv[1]))
    results = {k:measure(groups,k,list(range(5))) for k in ("adapted_pds", *FILES, "peers")}
    results["proxy"] = measure(groups,"proxy",[1,3])
    results["peers_two"] = measure(groups,"peers",[1,3])
    print(json.dumps(results, sort_keys=True, indent=2, allow_nan=False))
