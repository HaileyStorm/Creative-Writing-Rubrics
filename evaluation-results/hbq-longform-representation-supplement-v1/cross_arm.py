"""Same-case representation access across arms, and separate within-arm repeats."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

from admission import CONTRACT, CONTEXTS, PROFILE, extract, read


def load(root):
    profile = read(root/"profile.json",PROFILE)
    inventory = read(root/"private/inventory.json",profile["inventory_sha256"])
    ledger = read(root/"private/ledger.json",profile["private_ledger_sha256"])
    records = {r["request_sha256"]:r for r in ledger}
    planned = set()
    banks = {"strict":{}, "projected":{}}
    for item in inventory:
        r = item["request"]
        if r["contract"]!=CONTRACT or r["endpoint"]!="sol":
            continue
        key = (r["work_id"],r["case_id"]),r["context_arm"],r["repeat"],r["arm"]
        if key in planned:
            raise ValueError("Duplicate case slot")
        planned.add(key)
        if item["state"]!="accepted":
            continue
        row = records[r["request_sha256"]]
        value = extract(row["response"],r["arm"],r)
        if (row["logical_sample_id"]!=r["logical_sample_id"] or row["new_votes"] or
                value!=extract(row["original_response"],r["arm"],r)):
            raise ValueError("Projection mismatch")
        sources = tuple(row["source_commitments"][k]["sha256"] for k in ("available","task_context"))
        locations = [set(loc["source_id"] for loc in q["locations"]) for q in row["certificate"]["quotes"]]
        entry = value,sources,bool(locations) and all(s=={"available"} for s in locations)
        banks["projected"][key] = entry
        if item["strict_state"]=="accepted":
            banks["strict"][key] = entry
    cases = {k[0] for k in planned}
    if len(cases)!=6 or planned!={(a,c,t,m) for a in cases for c in CONTEXTS
                                  for t in range(3) for m in ("hbq","holistic")}:
        raise ValueError("Unexpected diagnostic cohort")
    return cases,banks


def summarize(cases,bank,context):
    paired = Counter()
    repeat = {"hbq":Counter(),"holistic":Counter()}
    for case in cases:
        for t in range(3):
            h = bank.get((case,context,t,"hbq"))
            g = bank.get((case,context,t,"holistic"))
            if not h or not g:
                paired["hbq_only" if h else "holistic_only" if g else "neither"] += 1
                continue
            if h[1]!=g[1]:
                raise ValueError("Different representation or task context")
            states = set(h[0].values())
            label = ("all_abstain" if states=={"CANNOT_ASSESS"} else
                     "all_assessed" if states<={"YES","NO"} else "mixed")
            status = "rated" if g[0] is not None else "abstain"
            paired[label+"_"+status] += 1
            if status=="rated" and g[2]:
                paired["rated_with_available_quotes_only"] += 1
        for arm,counts in repeat.items():
            for a,b in combinations(range(3),2):
                left,right = (bank.get((case,context,t,arm)) for t in (a,b))
                if not left or not right:
                    counts["missing"] += 1
                    continue
                if left[1]!=right[1]:
                    raise ValueError("Different repeat sources")
                counts["matched"] += 1
                x,y = left[0],right[0]
                if arm=="hbq":
                    if x.keys()!=y.keys():
                        raise ValueError("Unmatched questions")
                    counts.update(x[k]+"->"+y[k] for k in x)
                elif x is None or y is None:
                    counts["both_abstain" if x is y else "one_abstains"] += 1
                else:
                    counts["both_rated"] += 1
                    counts["absolute_drift_sum"] += abs(x-y)
                    counts["unchanged"] += int(x==y)
    return dict(cross_arm=paired,within_arm=repeat)


if __name__=="__main__":
    cases,banks = load(Path(sys.argv[1]))
    results = {p:{c:summarize(cases,b,c) for c in CONTEXTS} for p,b in banks.items()}
    print(json.dumps(dict(profile_sha256=PROFILE,planned_per_context=18,policies=results),
                     sort_keys=True,indent=2))
