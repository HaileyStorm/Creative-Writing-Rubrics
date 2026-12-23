"""Retrospective psychological-depth facets on the exposed 51-story panel."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
import analyze as prior
from domain_votes import LOADER

FACETS = {
    "craft.narrative.characterization": ("dimensionality", "behavior", "motives", "contradiction"),
    "craft.narrative.theme_and_subtext": ("subtext", "development", "counterpoint", "open_questions"),
    "core.emotional_and_intellectual_effect": ("intended_effect", "earned_emotion", "modulation", "aftermath"),
}
METHODS = ("cwr", "effect", "pds", "words", "balanced", "weakest")


def attach(root, groups):
    base = root / "psychdepth-practical-20261208"
    inventory = json.loads(prior.read(base/"verified-predictions/manifest-known-through-061.json", prior.INVENTORY))
    pins = {r["case"]:r["sha256"] for r in inventory["records"]}
    coverage = {m:Counter() for m in FACETS}
    for group in groups.values():
        for item in group:
            case = "case-%03d" % item["case"]
            pred = json.loads(prior.read(base/"verified-predictions"/(case+".json"),pins[item["case"]]))
            score = json.loads(prior.read(base/case/"cwr-run/score.json",pred["cwr_local_replay"]["score_sha256"]))
            bank = {q["question_id"]:q["verdict"] for d in score["domains"] for q in d["questions"]}
            values = []
            for module, leaves in FACETS.items():
                states = Counter(bank[module+"."+leaf] for leaf in leaves)
                coverage[module].update(states)
                assessed = states["YES"]+states["NO"]
                if not assessed:
                    raise ValueError("Missing facet")
                values.append(F(states["YES"],assessed))
            item["balanced"] = sum(values)/len(values)
            item["weakest"] = min(values)
    return coverage


def compare(groups, same):
    points, contributions = [], []
    ties = Counter()
    pairs = human_ties = 0
    cases = set()
    for group in groups.values():
        grid, changes = [], []
        for a,b in combinations(group,2):
            if same and a["profile"]!=b["profile"]:
                continue
            cases.update((a["case"],b["case"]))
            human = np.array([prior.sign(x,y) for x,y in zip(a["labels"],b["labels"],strict=True)])
            signs = np.array([prior.sign(a[k],b[k]) for k in METHODS])
            pairs += 1
            human_ties += int(sum(human==0))
            ties.update(k for k,s in zip(METHODS,signs) if s==0)
            credit = (1+human[:,None]*signs)/2
            grid.append(credit)
            changes.append((credit[:,4:]-credit[:,0:1])*(signs[4:]!=0))
        if grid:
            points.append(np.mean(grid,axis=0))
            contributions.append(np.mean(changes,axis=0))
    x = np.array(points)
    estimates = x.mean(axis=(0,1))
    rng = np.random.default_rng(20261223)
    p = rng.integers(len(x),size=(10000,len(x),1))
    r = rng.integers(5,size=(10000,1,5))
    draws = x[p,r].mean(axis=(1,2))
    methods = {}
    for i,k in enumerate(METHODS):
        row = dict(credit=float(estimates[i]), ties=ties[k])
        if i>=4:
            strict = float(np.mean(contributions,axis=(0,1))[i-4])
            row.update(strict_change_vs_cwr=strict, tie_change_vs_cwr=float(estimates[i]-estimates[0]-strict))
            row["minus"] = {other:dict(delta=float(estimates[i]-estimates[j]),
                interval=np.quantile(draws[:,i]-draws[:,j],[.025,.975]).tolist())
                for j,other in enumerate(METHODS[:4])}
        methods[k] = row
    return dict(premises=len(x), stories=len(cases), pairs=pairs, human_ties=human_ties, methods=methods)


def main(root):
    prior.read(Path(prior.__file__),LOADER)
    groups = prior.load(root)
    coverage = attach(root,groups)
    endpoints = {}
    for k in METHODS[4:]:
        vals = [r[k] for group in groups.values() for r in group]
        endpoints[k] = dict(distinct=len(set(vals)), floor=vals.count(0), ceiling=vals.count(1),
                            near_floor=sum(v<=F(1,10) for v in vals), near_ceiling=sum(v>=F(9,10) for v in vals))
    print(json.dumps(dict(loader=LOADER,seed=20261223,draws=10000,coverage=coverage,endpoints=endpoints,
                          all_pairs=compare(groups,False),same_strategy=compare(groups,True)),
                     indent=2,sort_keys=True,allow_nan=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
