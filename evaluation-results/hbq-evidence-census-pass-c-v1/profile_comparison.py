"""Reconstruct three historical LAMP rules on common professional pairs, using census C."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean
from types import SimpleNamespace
import sys

from census import digest
from matched_preference import direction, inputs, summary, PINS

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.core import compile_bundle, compiled_questions, load_bundles, load_modules, resolve_bundle

JOIN = "081268b5804c4039e9ccc34b128a1a39b97e448c0394f13e1944585b55edda64"
RULES = ("baseline","candidate","r391")


def compile_weights(plan):
    paths = {}
    for path,pin in plan["runtime_pins"].items():
        if Path(path).name in ("all_modules.yaml","all_bundles.yaml"):
            if sha256(Path(path).read_bytes()).hexdigest()!=pin:
                raise ValueError("Historical catalog changed")
            paths[Path(path).name]=path
    bundle = resolve_bundle(load_bundles(paths["all_bundles.yaml"]),"prose.short_form")
    compiled = compile_bundle(load_modules(paths["all_modules.yaml"]),bundle)
    weights = {r["question"]["id"]:(r["module_id"],r["effective_weight"])
               for r in compiled_questions(compiled) if r["question"]["id"] in plan["question_ids"]}
    if len(weights)!=47:
        raise ValueError("Incomplete projection")
    return weights


def project(bank,weights,plan,profile):
    if set(bank)!=set(weights):
        raise ValueError("Incomplete bank")
    numerator,denominator = defaultdict(float),defaultdict(float)
    for q,(module,w) in weights.items():
        w *= plan["scene_leaf_multipliers"].get(q,1)
        if bank[q] in ("YES","NO"):
            denominator[module]+=w
            if bank[q]=="YES":
                numerator[module]+=w
    points={m:100*numerator[m]/d for m,d in denominator.items()}
    base=mean(points[m] for m in plan["baseline_modules"])
    scene=points[plan["added_module_id"]]
    multi=profile["multipliers"]
    joint=sum(points[m]*w for m,w in zip(profile["module_order"],multi,strict=True))/sum(multi)
    return dict(baseline=base,candidate=.875*base+.125*scene,r391=joint)


def agreement(scores, pairs, common, rule, unanimous):
    rows = []
    for group,a,b,truth in pairs:
        if not {a,b} <= common:
            continue
        orders = tuple(truth*direction(scores[ep,a,t][rule],scores[ep,b,t][rule])
                       for t in ("main","repeat") for ep in ("grok","sol"))
        rows.append((group,orders,(group,a,b) in unanimous))

    def measure(subset):
        outcomes = Counter()
        for _, signs, _ in subset:
            if 0 in signs:
                outcomes["any_tie"] += 1
            elif len(set(signs)) == 1:
                outcomes["all_right" if signs[0] == 1 else "all_wrong"] += 1
            elif signs[:2] == signs[2:]:
                outcomes["stable_opposition"] += 1
            else:
                outcomes["changed"] += 1
        n = len(subset)
        return dict(pairs=n, four=dict(outcomes),
                    unanimous_rate=(outcomes["all_right"]+outcomes["all_wrong"])/n,
                    net=(outcomes["all_right"]-outcomes["all_wrong"])/n)

    report = measure(rows)
    report["between"] = [summary([(g,v[i],v[i+1]) for g,v,_ in rows])["outcomes"] for i in (0,2)]
    report["unanimous_assessors"] = measure([r for r in rows if r[2]])
    omissions = [measure([r for r in rows if r[0]!=g]) for g in sorted({r[0] for r in rows})]
    report["omit_group_range"] = {k:[min(v[k] for v in omissions),max(v[k] for v in omissions)]
                                  for k in ("unanimous_rate","net")}
    return report


def reconstruct(root,ledger):
    plan,prior,joint,alignment,pred=inputs(root)
    raw=(root/"OPENED_JOINT_MODULE_CANDIDATE_R391.json").read_bytes()
    if sha256(raw).hexdigest()!=joint["candidate_sha256"]:
        raise ValueError("Wrong R391 profile")
    profile=json.loads(raw)
    slots=json.loads(ledger.read_bytes())["slots"]
    if digest(slots)!=JOIN:
        raise ValueError("Census join differs")
    weights=compile_weights(plan)
    ids={digest(r["sample_id"]):r["sample_id"] for r in plan["passes"]}
    banks=defaultdict(dict)
    for slot in slots:
        key=slot["sample_sha256"]
        if slot["accepted"] and key in ids:
            bank=banks[slot["endpoint"],ids[key],slot["scope"]]
            for leaf in slot["leaves"]:
                q=leaf["question_id"]
                if q in bank:
                    raise ValueError("Duplicate question")
                bank[q]=leaf["verdict"]
    scores={}
    for ep,data in joint["scores"].items():
        for sample,historical in data.items():
            for phase in ("main","repeat"):
                key=ep,sample,phase
                bank=banks[key]
                if historical[phase] is None:
                    if len(bank)!=39 or phase!="repeat" or ep!="sol":
                        raise ValueError("Unexpected missing bank")
                    continue
                row=scores[key]=project(bank,weights,plan,profile)
                if not isclose(row["r391"],historical[phase],abs_tol=1e-9):
                    raise ValueError("R391 replay differs")
                if phase=="main":
                    for rule in RULES[:2]:
                        if not isclose(row[rule],pred["scores"][ep][sample][rule]["point"],abs_tol=1e-9):
                            raise ValueError("Original score differs")
    if len(scores)!=47:
        raise ValueError("Expected 24 main and 23 repeat banks")
    groups=defaultdict(dict)
    for r in plan["passes"]:
        groups[r["group_id_local_only"]][r["variant_id_local_only"]]=r["sample_id"]
    pairs=[(g["id"],groups[g["id"]][p["a_local"]],groups[g["id"]][p["b_local"]],p["majority_relation"])
           for g in alignment["groups"] if g["id"] in groups for p in g["pairs"]]
    common={s for s in ids.values() if all((ep,s,"repeat") in scores for ep in joint["scores"])}
    unanimous={(g["id"],groups[g["id"]][p["a_local"]],groups[g["id"]][p["b_local"]])
               for g in alignment["groups"] if g["id"] in groups for p in g["pairs"]
               if p["assessor_votes_for_a"] in (0,3)}
    return SimpleNamespace(plan=plan, joint=joint, profile=profile, weights=weights, banks=banks,
                           scores=scores, groups=groups, pairs=pairs, common=common,
                           unanimous=unanimous, prior=prior, ids=ids)


def main(root,ledger):
    data = reconstruct(root,ledger)
    joint, weights, scores, groups = data.joint, data.weights, data.scores, data.groups
    pairs, common, unanimous, prior, ids = data.pairs, data.common, data.unanimous, data.prior, data.ids
    report={}
    for ep in joint["scores"]:
        report[ep]={}
        for rule in RULES:
            def point(s,t):
                return scores[ep,s,t][rule]
            available={s for s in ids.values() if (ep,s,"repeat") in scores}
            def compare(selected):
                rows=[(g,*(truth*direction(point(a,t),point(b,t)) for t in ("main","repeat")))
                      for g,a,b,truth in pairs if {a,b}<=selected]
                drift={s:abs(point(s,"main")-point(s,"repeat")) for s in sorted(selected)}
                result=summary(rows)
                stable_rates=[]
                mean_drifts=[]
                for omitted,variants in groups.items():
                    kept=[x==y!=0 for g,x,y in rows if g!=omitted]
                    stable_rates.append(mean(kept))
                    mean_drifts.append(mean(v for s,v in drift.items() if s not in variants.values()))
                result["omit_group_range"].update(
                    stable_strict=[min(stable_rates),max(stable_rates)],
                    drift=[min(mean_drifts),max(mean_drifts)])
                values=[point(s,t) for s in selected for t in ("main","repeat")]
                return dict(result,mean_absolute_drift=mean(drift.values()),max_drift=max(drift.values()),
                            scores=len(values),floor=values.count(0),ceiling=values.count(100),
                            near_floor=sum(x<=10 for x in values),near_ceiling=sum(x>=90 for x in values))
            full=compare(available)
            if rule!="r391":
                old=prior["cohorts"]["combined"]["endpoints"][ep]
                stable=sum(full["outcomes"].get(k,0) for k in ("correct_both","wrong_both","both_tied"))
                if (stable!=old["within_triplet_pair_order_stability"][rule]["stable"] or
                        not isclose(full["mean_absolute_drift"],old["score_point_absolute_difference"][rule]["mean"],abs_tol=1e-9)):
                    raise ValueError("Historical repeat readout differs")
            report[ep][rule]=dict(available=full,common=compare(common))
    print(json.dumps(dict(census_join=JOIN,inputs=PINS,profile=joint["candidate_sha256"],
                          weight_digest=digest(weights),common_passages=len(common),methods=report,
                          agreement={k:agreement(scores,pairs,common,k,unanimous) for k in RULES}),
                     sort_keys=True,indent=2,allow_nan=False))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
