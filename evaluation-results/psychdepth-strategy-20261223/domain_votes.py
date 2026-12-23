"""Inspect domain disagreement without tuning weights on PsychDepth reader labels."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np
import analyze as prior

LOADER = "1ca3cb2a3b502dd64241d84a7d2160da33519ac6a4980c5c5da53f120245d4db"
METHODS = ("cwr", "vote", "effect", "pds", "words")


def attach(root, groups):
    base = root/"psychdepth-practical-20261208"
    inventory = json.loads(prior.read(base/"verified-predictions/manifest-known-through-061.json", prior.INVENTORY))
    pins = {record["case"]: record["sha256"] for record in inventory["records"]}
    keys = None
    for group in groups.values():
        for item in group:
            case = "case-%03d" % item["case"]
            pred = json.loads(prior.read(base/"verified-predictions"/(case+".json"), pins[item["case"]]))
            score = json.loads(prior.read(base/case/"cwr-run/score.json", pred["cwr_local_replay"]["score_sha256"]))
            domains = {r["domain_id"]: F(str(r["score"]["observed"]))/F(str(r["nominal_points"]))
                       for r in score["domains"]}
            if keys is None:
                keys = sorted(domains)
            if sorted(domains) != keys or len(domains) != len(score["domains"]):
                raise ValueError("Domain membership differs")
            item["domains"] = [domains[k] for k in keys]
    return keys


def summarize(by_premise):
    records = [r for group in by_premise.values() for r in group]
    grid = np.array([np.mean([r[0] for r in group], axis=0) for group in by_premise.values()])
    means = grid.mean(axis=(0, 1))
    out = dict(premises=len(grid), pairs=len(records), reader_ties=sum(r[2] for r in records),
               ties=dict(zip(METHODS, np.sum([r[1] for r in records], axis=0).tolist())),
               credit=dict(zip(METHODS, means.tolist())))
    if len(grid) >= 2:
        rng = np.random.default_rng(20261223)
        p = rng.integers(len(grid), size=(10000, len(grid), 1))
        r = rng.integers(5, size=(10000, 1, 5))
        draws = grid[p, r].mean(axis=(1, 2))
        out["vote_minus"] = {
            name: dict(point=float(means[1]-means[j]),
                       ci95=np.percentile(draws[:, 1]-draws[:, j], [2.5, 97.5]).tolist())
            for j, name in enumerate(METHODS) if name != "vote"}
    return out


def main(root, output):
    prior.read(Path(prior.__file__), LOADER)
    groups = prior.load(root)
    domains = attach(root, groups)
    splits = defaultdict(lambda: defaultdict(list))
    geometry = Counter()
    contributions = Counter()
    for key, group in groups.items():
        edges = {}
        for a, b in combinations(group, 2):
            votes = [prior.sign(x, y) for x, y in zip(a["domains"], b["domains"], strict=True)]
            margin = sum(votes)
            vote = prior.sign(margin, 0)
            edges[a["case"], b["case"]] = vote
            signs = np.array([vote if k == "vote" else prior.sign(a[k], b[k]) for k in METHODS])
            readers = np.array([prior.sign(x, y) for x, y in zip(a["labels"], b["labels"], strict=True)])
            record = ((1 + readers[:, None]*signs)/2, signs == 0, int(sum(readers == 0)))
            if not signs[0]:
                raise ValueError("Unexpected CWR tie")
            direction = "split" if not vote else ("supports" if vote == signs[0] else "reverses")
            # Keep the original denominators even when a premise has no such pairs.
            gain = int(readers.sum()) * (vote - int(signs[0]))
            contributions[direction] += F(gain, 2*len(readers)*len(groups)*(len(group)*(len(group)-1)//2))
            scopes = ["all", direction, "same_strategy" if a["profile"] == b["profile"] else "different_strategy"]
            if -1 in votes and 1 in votes:
                scopes.append("conflicting")
            elif vote:
                scopes.append("dominant")
            else:
                scopes.append("all_tied")
            if vote and all((margin-x)*vote > 0 for x in votes):
                scopes.append("strict_after_any_one_omission")
            for scope in scopes:
                splits[scope][key].append(record)
        for a, b, c in combinations([item["case"] for item in group], 3):
            x, y, z = edges[a, b], edges[b, c], -edges[a, c]
            geometry["triples"] += 1
            geometry["strict"] += bool(x*y*z)
            geometry["cycles"] += bool(x and x == y == z)
            geometry["inconsistent_ties"] += bool(not x*y*z and abs(x+y+z) > 0)
    results = {k: summarize(v) for k, v in splits.items()}
    saved = json.loads(Path(__file__).with_name("strategy-v2.json").read_bytes())["comparisons"]
    for here, old in [("all", "all"), ("same_strategy", "same"), ("different_strategy", "different")]:
        for k in ("cwr", "effect", "words", "pds"):
            if abs(results[here]["credit"][k]-saved[old]["credit"][k]) > 1e-12:
                raise ValueError("Prior credit differs")
    if abs(float(sum(contributions.values()))-results["all"]["vote_minus"]["cwr"]["point"]) > 1e-12:
        raise ValueError("Gain decomposition differs")
    out = dict(domains=domains, triples=geometry, splits=results, loader=LOADER,
               contribution_to_gain={k: str(v) for k, v in contributions.items()},
               script=sha256(Path(__file__).read_bytes()).hexdigest(), numpy=np.__version__)
    with output.open("x", encoding="utf8", newline="\n") as f:
        json.dump(out, f, allow_nan=False, sort_keys=True, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
