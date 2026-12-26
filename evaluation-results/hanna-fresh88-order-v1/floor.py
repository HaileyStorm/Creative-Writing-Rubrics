"""Historical penalty and floor sensitivity; no regrading."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from judges import JUDGES, historical, report, estimate

PIN = "a12006a933057c7e98a0c7c9f88456b160fd79004ecdad9e1f44879596a1ca9e"
BOUNDS = {"full":(0,100), "base":(0,100), "net":(-18,100), "proportional":(0,100),
          "without_incomplete":(0,100)}


def load(development, paired, grok, sol):
    groups, index = historical(development, paired)
    digest = sha256()
    for key, item in sorted(index.items()):
        item.update(base=[], net=[], proportional=[], upper=[], scored=True,
                    without_incomplete=[], deductions=[])
        for j,path in enumerate((grok/key/"run-01/score.json", sol/key/"score.json")):
            raw = path.read_bytes()
            digest.update(sha256(raw).digest())
            r = json.loads(raw, parse_float=F)
            base = r["base_score"]["observed"]
            penalty = r["penalty_deduction"]["observed"]
            final = r["final_score"]["observed"]
            if (r["artifact_id"]!=key or r["hard_gate_status"]!="VALID"
                    or r["status"] not in ("SCORED","PROVISIONAL")
                    or sum(v["cap_points"] for v in r["penalties"])!=18 or not 0<=penalty<=18
                    or final!=item["full"][j] or abs(max(0,base-penalty)-final)>F(1,10000)):
                raise ValueError("Different historical score or deduction")
            item["scored"] &= r["status"]=="SCORED"
            item["base"].append(base)
            item["net"].append(base-penalty)
            parts = {v["module_id"]:v["deduction"]["observed"] for v in r["penalties"]}
            if abs(sum(parts.values())-penalty)>F(2,10000):
                raise ValueError("Module total differs")
            item["deductions"].append(parts)
            item["without_incomplete"].append(max(0,base-penalty+parts["penalty.unflagged_incomplete"]))
            item["upper"].append(r["final_score"]["upper"])
            item["proportional"].append(base*(1-F(penalty)/100))
    if digest.hexdigest()!=PIN:
        raise ValueError("Score bytes differ")
    return list(groups.values())

def measure(groups):
    out = report(groups, BOUNDS, bounds=BOUNDS)
    for j,judge in enumerate(JUDGES):
        zeros = [r for g in groups for r in g if r["full"][j]==0]
        out[judge]["zeros"] = dict(count=len(zeros), positive_base=sum(r["base"][j]>0 for r in zeros),
                                   negative_net=sum(r["net"][j]<0 for r in zeros),
                                   positive_upper=sum(r["upper"][j]>0 for r in zeros))
        out[judge]["modules"] = {k: dict(
            applied=sum(r["deductions"][j][k]>0 for g in groups for r in g),
            at_zero=sum(r["deductions"][j][k]>0 for r in zeros),
            above_zero_without=sum(r["net"][j]+r["deductions"][j][k]>F(2,10000) for r in zeros))
            for k in zeros[0]["deductions"][j]}
        transitions = Counter()
        gaps = []
        for g in groups:
            differences = []
            for a,b in combinations(g,2):
                if a["target"]==b["target"]:
                    continue
                if a["target"]<b["target"]:
                    a,b = b,a
                def order(k):
                    x,y = a[k][j],b[k][j]
                    return int(x>y)-int(x<y)
                differences.append((order("proportional")-order("base"))/2)
                for start,end in (("base","net"),("net","full"),("full","proportional"),
                                  ("full","without_incomplete")):
                    labels = {1:"right",0:"tie",-1:"wrong"}
                    transitions[f"{start}_{end}:{labels[order(start)]}_{labels[order(end)]}"] += 1
            if differences:
                gaps.append(sum(differences)/len(differences))
        out[judge]["changes"] = transitions
        out[judge]["proportional_minus_base"] = estimate(gaps)
    return out


def analyze(groups):
    valid = [[r for r in g if r["scored"]] for g in groups]
    all_rows, scored = measure(groups), measure([g for g in valid if g])
    cross = all_rows["cross"]
    passed = (all(all_rows[j]["proportional"]["minus_full"]["ci95"][0]>0 and
                  scored[j]["proportional"]["minus_full"]["point"]>0 for j in JUDGES)
              and cross["proportional"]["equal_prompt_net"]["point"]>cross["full"]["equal_prompt_net"]["point"])
    return dict(all_rows=all_rows, scored=scored, passed=passed, score_pin=PIN)


if __name__ == "__main__":
    print(json.dumps(analyze(load(*map(Path,sys.argv[1:]))), indent=2, sort_keys=True, allow_nan=False))
