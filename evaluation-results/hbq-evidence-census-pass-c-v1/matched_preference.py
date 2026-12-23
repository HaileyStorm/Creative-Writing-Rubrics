"""Historical R391 repeated orders against already opened LAMP professional majorities."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import mean
import sys

PINS = {
    "batch35-repeatability-plan-r356/plan.json":"46b0e7a7882141fd0aee927d68886faa5b117920207f6537125b72cafb16574c",
    "batch35-repeatability-readout-r363.json":"622651eb9f9035fd149002e4a4da75c9dfecdc109d9d7e78eb4768df6af730e0",
    "opened-joint-profile-repeatability-r393.json":"85ff4e7d195b81293fb133efd6861386a7f23c4725a58c9443c3d93328dbee3a",
    "batch35-scene-alignment-r350.json":"ebf983b14b653b63efe90755c6be0e0e069f02578db95ac86fe138001467c7be",
    "batch35-scene-predictions-r347.json":"3e1b1ba688b9ea32e9dbb5a8bc5f70365c780528a570add12a7b7730cf629638",
}


def inputs(root):
    for name,pin in PINS.items():
        data=(root/name).read_bytes()
        if sha256(data).hexdigest()!=pin:
            raise ValueError("Changed historical input: "+name)
        yield json.loads(data)


def direction(x,y):
    return int(x-y>1e-9)-int(y-x>1e-9)


def metrics(rows):
    a,b=zip(*[(x,y) for _,x,y in rows])
    return dict(main=mean((1+x)/2 for x in a),repeat=mean((1+y)/2 for y in b),
                correct_both=mean(x==y==1 for x,y in zip(a,b)),
                wrong_both=mean(x==y==-1 for x,y in zip(a,b)))


def summary(rows):
    counts=Counter("correct_both" if x==y==1 else "wrong_both" if x==y==-1 else
                   "both_tied" if x==y==0 else "one_tied" if x*y==0 else "reversed"
                   for _,x,y in rows)
    omitted=[metrics([r for r in rows if r[0]!=g]) for g in {r[0] for r in rows}]
    return dict(pairs=len(rows),outcomes=dict(counts),credit=metrics(rows),
                omit_group_range={k:[min(v[k] for v in omitted),max(v[k] for v in omitted)] for k in omitted[0]})


def main(root):
    plan,prior,joint,alignment,pred=inputs(root)
    if (alignment["pretarget_predictions_sha256"]!=plan["blind_predictions_sha256"]
            or pred["plan_sha256"]!=plan["main_plan_sha256"]
            or prior["repeat_manifest_sha256"]!=joint["native_repeat_manifest_sha256"]
            or not plan["repeat_identity_is_distinct_from_main"] or not plan["exact_prompt_bytes_reused_from_main"]):
        raise ValueError("Different prediction or repeat commitments")
    samples=defaultdict(dict)
    for r in plan["passes"]:
        if r not in pred["passes"]:
            raise ValueError("Repeat source does not match the main pass")
        samples[r["group_id_local_only"]][r["variant_id_local_only"]]=r["sample_id"]
    pairs=[]
    for g in alignment["groups"]:
        if g["id"] not in samples:
            continue
        mapping=samples[g["id"]]
        for r in g["pairs"]:
            truth=1 if r["assessor_votes_for_a"]>=2 else -1
            if truth!=r["majority_relation"]:
                raise ValueError("Inconsistent majority")
            pairs.append((g["id"],mapping[r["a_local"]],mapping[r["b_local"]],truth))
    expected={frozenset(pair) for group in samples.values() for pair in combinations(group.values(),2)}
    if len(pairs)!=12 or {frozenset((a,b)) for _,a,b,_ in pairs}!=expected:
        raise ValueError("Missing or duplicate triplet comparison")
    scores=joint["scores"]
    common={s for s in scores["sol"] if all(bank[s]["repeat"] is not None for bank in scores.values())}
    matched=[r for r in pairs if set(r[1:3])<=common]
    out={}
    decisions={}
    for endpoint,bank in scores.items():
        rows=[]
        for g,a,b,t in pairs:
            if bank[a]["repeat"] is None or bank[b]["repeat"] is None:
                continue
            rows.append((g,*(t*direction(bank[a][k],bank[b][k]) for k in ("main","repeat"))))
        if sum(a==b for _,a,b in rows)!=joint["endpoint_summary"][endpoint]["within_triplet_pairs_stable"]:
            raise ValueError("Stability recount differs")
        decisions[endpoint]=[(g,*(t*direction(bank[a][k],bank[b][k]) for k in ("main","repeat")))
                             for g,a,b,t in matched]
        comparison={}
        for m in ("baseline","candidate"):
            first={s:pred["scores"][endpoint][s][m]["point"] for s in common}
            comparison[m]=mean((1+t*direction(first[a],first[b]))/2 for _,a,b,t in matched)
        values=[bank[s][k] for s in sorted(common) for k in ("main","repeat")]
        out[endpoint]=dict(available=summary(rows),common=summary(decisions[endpoint]),
            common_first_pass_controls=comparison,common_scores=len(values),floor=values.count(0),
            ceiling=values.count(100),near_floor=sum(v<=10 for v in values),near_ceiling=sum(v>=90 for v in values),
            mean_absolute_drift=mean(abs(bank[s]["main"]-bank[s]["repeat"]) for s in sorted(common)),
            original_profile_repeat_counts=prior["cohorts"]["combined"]["endpoints"][endpoint]["within_triplet_pair_order_stability"])
    between={}
    for i,k in enumerate(("main","repeat"),1):
        between[k]=dict(Counter("both_correct" if a[i]==b[i]==1 else "both_wrong" if a[i]==b[i]==-1
                                else "opposite" if a[i]*b[i]<0 else "at_least_one_tie"
                                for a,b in zip(decisions["grok"],decisions["sol"],strict=True)))
    print(json.dumps(dict(inputs=PINS,candidate_sha256=joint["candidate_sha256"],common_variants=len(common),
                          common_pairs=len(matched),endpoints=out,between_judges=between),sort_keys=True,indent=2))


if __name__=="__main__":
    main(Path(sys.argv[1]))
