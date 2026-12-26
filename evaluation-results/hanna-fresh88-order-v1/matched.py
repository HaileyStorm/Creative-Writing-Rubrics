"""Match frozen stories by content, not by cross-study item identifiers."""
import base64
import runpy
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

from analyze import GROK, JUDGES, METHODS, estimate, inputs, mae, orders

ITEMS = "e464ecd5748164ab96a7ba88ae03e0a777edd945ab5fbaee42c38d5ccaae4ec5"


def join(freeze, grok, sol, collector, development):
    groups = inputs(freeze, grok, sol, collector)
    raw = development.read_bytes()
    if sha256(raw).hexdigest() != ITEMS:
        raise ValueError("Different development projection")
    archive = list(map(json.loads, raw.splitlines()))
    api = runpy.run_path(str(GROK/"study.py"))
    dims = api["DIMENSIONS"]
    by_id = {r["id"]: r for g in groups for r in g}
    matched = {}
    for cell in api["_schedule"](freeze)["cells"]:
        payload = json.loads(base64.b64decode(cell["payload_base64"], validate=True))
        story, prompt = [sha256(payload[k].encode()).hexdigest() for k in ("writing","prompt")]
        row, = [r for r in archive if r["story_sha256"] == story and r["prompt_sha256"] == prompt]
        key = cell["item_id"]
        if (row["human_means"] != cell["target"] or row["prompt_group_id"] != cell["prompt_group_id"]
                or row["source_model"] == "Human" or matched.setdefault(key,row["item_id"]) != row["item_id"]):
            raise ValueError("Development match differs")
        item = by_id[key]
        item["development_id"] = row["item_id"]
        mapping = [row["hbq_mapping"][k] for k in dims]
        item["mapped"] = tuple(1+4*F(str(x["score"])) for x in mapping)
        item["full"] = sum(x["coverage"] == 1 for x in mapping)
        item["words"] = (len(payload["writing"].split()),)*6
        item["fixed"] = (3,)*6
    if len(archive)!=88 or len(set(matched.values()))!=19 or set(matched) & {r["item_id"] for r in archive}:
        raise ValueError("Unexpected overlap")
    return groups

def compare(groups):
    rows = [r for g in groups for r in g]
    output, rates, benefits = {}, {}, {}
    for key in ["fixed","mapped","words", *product(JUDGES,METHODS)]:
        name = key if isinstance(key,str) else "_".join(key)
        credit, errors, shuffled = [], [], []
        ties = strict = 0
        for group in groups:
            signed = [u*v for a,b in combinations(group,2)
                      for u,v in zip(orders(a[key],b[key],False),orders(a["reader"],b["reader"],False))
                      if v]
            if signed:
                credit.append(.5+.5*sum(signed)/len(signed))
                strict += len(signed)
                ties += signed.count(0)
            if key != "words":
                errors.append(mae(group,key))
                shuffled.append(float(sum(abs(x-y) for a,b in product(group,repeat=2)
                                          for x,y in zip(a[key],b["reader"]))/(6*len(group)**2)))
        rates[name] = credit
        result = dict(credit=estimate(credit), strict=strict, ties=ties)
        if errors:
            benefits[name] = [s-e for s,e in zip(shuffled,errors)]
            result.update(mae=estimate(errors), random_assignment=estimate(shuffled),
                          assignment_benefit=estimate(benefits[name]),
                          minus_fixed=estimate([e-mae(g,"fixed") for e,g in zip(errors,groups)]))
        output[name] = result
    for name, score in rates.items():
        output[name]["credit_minus_mapped"] = estimate([x-y for x,y in zip(score,rates["mapped"])])
    changes = {j:estimate([y-x for x,y in zip(benefits[j+"_baseline"], benefits[j+"_descendant"])])
               for j in JUDGES}
    return dict(items=len(rows), prompts=len(groups), fully_covered_mappings=sum(r["full"] for r in rows),
                complete_mapped_items=sum(r["full"]==6 for r in rows), methods=output,
                assignment_benefit_change=changes)


def analyze(groups):
    common = [[r for r in g if r["complete"]] for g in groups]
    return dict(all_scores=compare(groups), complete_prompts=compare([g for g in common if g]),
                development_sha256=ITEMS, draws=10000, seed=20261226)


if __name__ == "__main__":
    print(json.dumps(analyze(join(*map(Path,sys.argv[1:]))), sort_keys=True, indent=2, allow_nan=False))
