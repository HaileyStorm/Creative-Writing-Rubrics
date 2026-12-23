"""Three recorded poetry cycles. Only aggregate within-form rank comparisons."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

PIN = "4fea1950e29aad7442d37ae0ce9dbdbfc091069e53131261e7455f2e85cc46d7"
CYCLES = tuple(combinations(range(3), 2))
FREE = "poetry.free_verse"


def summary(ids, form, scores, scales, configs):
    pairs = [(a,b) for a,b in combinations(sorted(ids),2) if form[a] == form[b]]
    out = dict(poems=len(ids), forms=dict(Counter(form[a] for a in ids)), pairs=len(pairs),
               matching_hbq_config=sum(configs[a,i,j] for a in ids for i,j in CYCLES),
               cycle_contrasts=3*len(ids), methods={})
    for method,(low,high) in scales.items():
        def value(a,i):
            return scores[a,i][method]
        levels = [value(a,i) for a in ids for i in range(3)]
        drift = [abs(value(a,i)-value(a,j)) for a in ids for i,j in CYCLES]
        matched = [abs(value(a,i)-value(a,j)) for a in ids for i,j in CYCLES if configs[a,i,j]]
        same = Counter()
        for a,b in pairs:
            for i,j in CYCLES:
                if configs[a,i,j] and configs[b,i,j]:
                    x,y = value(a,i)-value(b,i), value(a,j)-value(b,j)
                    same["stable" if x*y>0 else "reversal" if x*y<0 else
                         "both_tied" if x==y==0 else "one_tie"] += 1
        patterns = Counter()
        for a,b in pairs:
            signs = {int(value(a,i)>value(b,i))-int(value(a,i)<value(b,i)) for i in range(3)}
            if signs == {0}:
                patterns["always_tied"] += 1
            elif {-1,1} <= signs:
                patterns["reversed"] += 1
            elif 0 in signs:
                patterns["intermittent_tie"] += 1
            else:
                patterns["stable_strict"] += 1
        out["methods"][method] = dict(
            hbq_config_matched_transitions=dict(same),
            hbq_config_matched_absolute_change=float(sum(matched,F())/len(matched)) if matched else None,
            scale=[low,high], floor=levels.count(low), ceiling=levels.count(high),
            unchanged=drift.count(0), mean_absolute_change=float(sum(drift,F())/len(drift)),
            **{k:patterns[k] for k in ("always_tied","intermittent_tie","reversed","stable_strict")})
    return out


def profiles(report):
    form, scores, configs = {}, {}, {}
    for r in report["per_artifact_hbq_repeatability"]:
        cfg = r["contract_and_configuration"]
        configs[r["artifact_id"],r["left_repeat"],r["right_repeat"]] = (
            isinstance(cfg,dict) and cfg["interpretation"]=="same_contract_configuration_repeat")
    for r in report["full_bank_profiles"]:
        a,i = r["artifact_id"],r["repeat"]
        form[a] = r["bundle_id"]
        scores[a,i] = row = {}
        if r["status"] != "SCORED":
            continue
        row["hbq"] = F(str(r["eligible_scalar"]))
        if form[a] == FREE:
            bank = next(z["questions"] for z in r["full_report"]["domains"] if z["domain_id"]=="poetry")
            questions = {q["question_id"].split(".")[-1]:q for q in bank}
            for name,keys in (("image",("image_concrete","image_relation")),
                              ("language",("image_concrete","image_relation","diction",
                                           "figurative","compression","no_cliche"))):
                qs = [questions[k] for k in keys if questions[k]["verdict"] in ("YES","NO")]
                weights = [F(str(q["weight"])) for q in qs]
                yes = [q["verdict"]=="YES" for q in qs]
                confidence = [F(str(q["confidence"])) for q in qs]
                row[name] = 100*sum(w*y for w,y in zip(weights,yes))/sum(weights)
                row[name+"_confidence"] = 100*sum(
                    w*(c if y else 1-c) for w,y,c in zip(weights,yes,confidence))/sum(weights)
    for r in report["native_comparator_profiles"]:
        key = r["artifact_id"],r["repeat"]
        if key not in scores or r["state"] != "assessed":
            continue
        scores[key][r["arm"]] = r["score"]
        if r["arm"] == "compact":
            scores[key]["compact_image_relations"] = r["dimensions"]["image_relations"]["value"]
    return form, scores, configs


def analyze(report):
    form, scores, configs = profiles(report)
    overall = dict(hbq=(0,100),compact=(1,5),holistic=(1,7),poemetric=(1,5))
    imagery = dict(image=(0,100),image_confidence=(0,100),language=(0,100),
                   language_confidence=(0,100),compact_image_relations=(1,5))
    result = {"report_sha256":PIN}
    for label,scales in (("overall",overall),("free_verse_imagery",imagery)):
        cohort = [a for a in form if label=="overall" or form[a]==FREE]
        available = {m:{a for a in cohort if all(m in scores[a,i] for i in range(3))} for m in scales}
        ids = set.intersection(*available.values())
        reused = {r["artifact_id"] for r in report["full_bank_profiles"] if r["unchanged_score_reused"]}
        result[label] = dict(planned=len(cohort), complete={m:len(v) for m,v in available.items()},
                             excluding_reused_banks=summary(ids-reused,form,scores,scales,configs),
                             matched=summary(ids,form,scores,scales,configs))
    return result


if __name__ == "__main__":
    data = Path(sys.argv[1]).read_bytes()
    if sha256(data).hexdigest() != PIN:
        raise ValueError("Expected closed poetry report")
    print(json.dumps(analyze(json.loads(data)), sort_keys=True, indent=2))
