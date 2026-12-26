"""Cross-judge rankings on existing historical aggregate scores."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from analyze import JUDGES, METHODS, SEED, estimate
from matched import join

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.repeat_rank_v1 import compare_repeat_orders

PAIRED = "3927b7f832b10ae76c5bb3466fc1b7c237ec63481e14cae03c05ec026e9ea356"


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Different historical projection")
    return raw


def historical(development, paired):
    manifest = json.loads(checked(paired/"manifest.json", PAIRED))
    primary = manifest["parents"]["fresh88_primary"]
    checked(development.parent/"manifest.json", primary["manifest"]["sha256"])
    a = checked(development, primary["items"]["sha256"])
    b = checked(paired/"items.jsonl", manifest["files"]["items.jsonl"]["sha256"])
    groups, index = defaultdict(list), {}
    paired_rows = {r["item_id"]:r for r in map(json.loads,b.splitlines())}
    if len(paired_rows)!=88 or len(b.splitlines())!=88:
        raise ValueError("Incomplete paired projection")
    for row in map(json.loads,a.splitlines()):
        other = paired_rows.pop(row["item_id"])
        if (any(row[k] != other[k] for k in ("item_id","prompt_group_id","execution_ordinal"))
                or row["hbq_full_observed_score"] != other["fresh88_hbq_observed_score"]):
            raise ValueError("Historical join differs")
        if row["source_model"] == "Human":
            continue
        ratings = row["human_ratings"]
        total = sum(F(str(x)) for values in ratings.values() for x in values)
        if (len(ratings)!=6 or any(len(v)!=3 for v in ratings.values())
                or abs(total/18-row["human_overall"])>1e-12):
            raise ValueError("Unexpected reference")
        item = dict(target=total, constant=[3,3],
                    full=[F(str(other[k+"_hbq_observed_score"])) for k in ("grok","fresh88")])
        groups[row["prompt_group_id"]].append(item)
        index[row["item_id"]] = item
    if paired_rows or len(index)!=80 or len(groups)!=39:
        raise ValueError("Historical sample differs")
    return groups, index


def panels(freeze, grok, sol, collector, development, paired):
    subset = join(freeze, grok, sol, collector, development)
    groups, index = historical(development, paired)
    for g in subset:
        for r in g:
            original = index[r["development_id"]]
            if original["target"] != 3*sum(r["reader"]):
                raise ValueError("Different reader totals")
            r.update(original)
            for name in METHODS:
                r[name] = [sum(r[j,name])/6 for j in JUDGES]
            r["length"] = [r["words"][0]]*2
            r["constant"] = [3]*2
    return list(groups.values()), subset

def report(groups, methods, *, bounds=None):
    items = [r for g in groups for r in g]
    pairs = [[(a,b) if a["target"]>b["target"] else (b,a) for a,b in combinations(g,2)
              if a["target"]!=b["target"]] for g in groups]
    pairs = [p for p in pairs if p]
    out = {}
    for j,judge in enumerate(JUDGES):
        baseline = None
        out[judge] = {}
        for name in methods:
            def credit(a,b):
                x,y = a[name][j],b[name][j]
                return (1+int(x>y)-int(x<y))/2
            scores = [sum(credit(a,b) for a,b in group)/len(group) for group in pairs]
            if name == "full":
                baseline = scores
            out[judge][name] = dict(credit=estimate(scores), minus_full=estimate(
                [x-y for x,y in zip(scores,baseline,strict=True)]))
    cross = {}
    for name in methods:
        if name in ("length","constant"):
            continue
        lo, hi = bounds[name] if bounds else (0, 100 if name=="full" else 5)
        scores = [[r[name][j] for r in items] for j in range(2)]
        counts = defaultdict(int)
        net_by_group = []
        for g in groups:
            if len(g)<2:
                continue
            panel = compare_repeat_orders(*[{str(i):r[name][j] for i,r in enumerate(g)} for j in range(2)],
                {str(i):r["target"] for i,r in enumerate(g)}, score_bounds=(lo,hi))
            for k,v in panel["ranks"].items():
                counts[k] += v
            for k in ("right_twice","wrong_twice"):
                counts[k] += panel["outcomes"][k]
            if panel["net_stable"] is not None:
                net_by_group.append(panel["net_stable"])
        if any(not lo<=x<=hi for values in scores for x in values):
            raise ValueError("Score outside range")
        cross[name] = dict(counts, equal_prompt_net=estimate(net_by_group),
            floor=[s.count(lo) for s in scores], ceiling=[s.count(hi) for s in scores],
            gap_pct=float(sum(abs(x-y) for x,y in zip(*scores))*100/((hi-lo)*len(items))),
            net=(counts["right_twice"]-counts["wrong_twice"])/sum(map(len,pairs)))
    return dict(items=len(items), groups=len(groups), eligible_groups=len(pairs),
                pairs=sum(len(g)*(len(g)-1)//2 for g in groups), strict=sum(map(len,pairs)),
                cross=cross, **out)


def analyze(full, subset):
    common = [[r for r in g if r["complete"]] for g in subset]
    methods = ("full",*METHODS,"length","constant")
    return dict(generated=report(full,("full","constant")), matched=report(subset,methods),
                complete=report([g for g in common if g],methods), draws=10000, seed=SEED,
                judge_order=JUDGES)


if __name__ == "__main__":
    print(json.dumps(analyze(*panels(*map(Path,sys.argv[1:]))), indent=2, sort_keys=True, allow_nan=False))
