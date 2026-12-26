"""Sensitivity across the saved lower, observed and upper values of six readings."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

from joint_repeat import source
from passages import index
from contract_replay import SECOND, check, checked


def analyze(first, second):
    load = source["load"]
    plan = load(second/"prepared-v1/plan.json","plan")
    original = load(first/"predictions-v1.private.json","first")
    refs = load(first/"references-v1.private.json","reference")
    banks = index(first,"live-cohesentia-v1"),index(second,"live-repeatability-v1")
    seals = sha256()
    for key in sorted(banks[1]):
        seals.update(sha256((banks[1][key][2].parent.parent/"completed.json").read_bytes()).digest())
    check(seals.hexdigest()==SECOND,"Repeat commitments differ")
    choices, targets, states = [], [], Counter()
    for case in plan["cases"]:
        n = case["source_ordinal"]-1
        ref, old = refs["rows"][n], original["rows"][n]
        check(ref["sourceKey"]==case["sourceKey"]==old["sourceKey"] and
              ref["holistic"]["state"]=="accepted","Reference mismatch")
        targets.append(ref["holistic"]["consensus"])
        for bank in banks:
            folder = bank[case["story_sha256"]][2].parent
            seal = folder.parent/"completed.json"
            if bank is banks[0]:
                checked(seal,old["completion_sha256"])
            score = json.loads(checked(folder/"score.json",json.loads(seal.read_bytes())["cwr"]["score_sha256"]))
            q = score["domains"][0]["questions"]
            difficulty, = [row for row in q if row["question_id"].endswith(".intentional_difficulty")]
            states[difficulty["verdict"]] += 1
            missing = [row for row in q if row["verdict"]=="CANNOT_ASSESS"]
            bounds = score["final_score"]
            lo, mid, hi = (bounds[k] for k in ("lower","observed","upper"))
            check(score["status"]=="SCORED" and
                  ((not missing and lo==mid==hi) or (missing==[difficulty] and lo<=mid<=hi and lo<hi)),
                  "Unexpected unresolved evidence")
            choices.append(tuple(dict.fromkeys((mid,lo,hi))))
    pairs = [(i,j) if targets[i]>targets[j] else (j,i) for i,j in combinations(range(len(targets)),2)
             if targets[i]!=targets[j]]
    check(len(pairs)==45 and sum(len(c)>1 for c in choices)==6,"Unexpected support")
    outcomes = []
    possible = [set() for _ in pairs]
    for scores in product(*choices):
        counts = Counter()
        for order,(i,j) in zip(possible,pairs):
            a,b = (scores[2*i+t]-scores[2*j+t] for t in (0,1))
            key = ("right" if min(a,b)>0 else "wrong" if max(a,b)<0 else
                   "reversal" if a*b<0 else "two_ties" if a==b else "one_tie")
            counts[key] += 1
            order.add(key)
        counts["net"] = (counts["right"]-counts["wrong"])/len(pairs)
        outcomes.append(counts)
    keys = ("right","wrong","reversal","two_ties","one_tie","net")
    return dict(states=states, strict=len(pairs), scenarios=len(outcomes),
                observed={k:outcomes[0][k] for k in keys},
                ranges={k:[min(o[k] for o in outcomes),max(o[k] for o in outcomes)] for k in keys},
                fixed={k:sum(s=={k} for s in possible) for k in keys[:-1]},
                variable=sum(len(s)>1 for s in possible))


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),sort_keys=True,indent=2))
