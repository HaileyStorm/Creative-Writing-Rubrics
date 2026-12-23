"""Historical competitor score decomposition, not alternative grading."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys

from score_stages import PROVENANCE, load_reports, stages, verified_result
from shared_readers import ANNOTATIONS, HBQ, checked, mean, sign

FIELDS = {"naplan_narrative_2022": ("criteria", "criterion_id"),
          "cambridge_igcse_0500_p2_mj_2024": ("components", "component_id"),
          "oregon_narrative_2017": ("traits", "trait_id")}


def parts(root, panel):
    rows = {}
    names = {}
    for cell in checked(root/"consolidation-provenance.json", PROVENANCE)["cells"]:
        arm = cell["arm_id"]
        if arm not in FIELDS:
            continue
        result = verified_result(cell)
        field, key = FIELDS[arm]
        x = {c[key]: c["score"] for c in result[field]}
        index = arm, cell["item_id"], cell["repetition"]-1
        if (index in rows or not x or len(x) != len(result[field])
                or any(type(v) is not int for v in x.values())
                or set(x) != names.setdefault(arm, set(x))
                or sum(x.values()) != result["total_score"]
                or result["total_score"] != panel[arm][index[1]][index[2]]):
            raise ValueError("Component binding differs")
        rows[index] = x
    return rows


def contrasts(rows, arm, pairs):
    totals, parts = Counter(), {}
    for a,b in pairs:
        for t in range(5):
            lo, hi = rows[arm,a,t], rows[arm,b,t]
            gap = sum(hi.values())-sum(lo.values())
            totals[sign(gap)] += 1
            for key in lo:
                delta = hi[key]-lo[key]
                counts = parts.setdefault(key, Counter())
                counts["points"] += delta
                counts["positive"] += int(delta > 0)
                counts["negative"] += int(delta < 0)
                counts["ties"] += int(delta == 0)
                # Half-credit units gained by retaining this component.
                diff = sign(gap)-sign(gap-delta)
                counts["gain_units"] += max(0, diff)
                counts["loss_units"] += max(0, -diff)
    return dict(pairs=len(pairs), correct=totals[1], wrong=totals[-1], tied=totals[0],
                components=parts)


def analyze(root, contract, annotations):
    panel,prompts,groups,human,reports = load_reports(root,contract)
    raw = checked(annotations, ANNOTATIONS)
    ratings = {"hanna-"+k:{r["worker_id"]:r["values"] for r in v} for k,v in raw.items()}
    if set(ratings) != set(human) or any(abs(mean(v,v)-human[i]) > 1e-12 for i,v in ratings.items()):
        raise ValueError("Reference mismatch")
    rows = parts(root,panel)
    out = {}
    for name,items in groups.items():
        stages(items,reports,human,panel,prompts)
        pairs = list(combinations(sorted(items,key=human.get),2))
        samples = {"all":pairs, "shared":[], "errors":[], "shared_errors":[], "rest":[],
                   "matched_errors":[]}
        for a,b in pairs:
            error = all(x > y for x,y in zip(panel[HBQ][a],panel[HBQ][b],strict=True))
            samples["errors" if error else "rest"].append((a,b))
            both = ratings[a].keys() & ratings[b].keys()
            if both:
                v = sign(mean(ratings[b],both)-mean(ratings[a],both))
                if v:
                    oriented = (a,b) if v > 0 else (b,a)
                    samples["shared"].append(oriented)
                    if error:
                        samples["shared_errors"].append(oriented)
                        samples["matched_errors"].append((a,b))
        out[name] = {k:{arm:contrasts(rows,arm,s) for arm in FIELDS}
                     for k,s in samples.items() if s and (k != "rest" or samples["errors"])}
    return dict(cohorts=out, reports=len(rows), annotations=ANNOTATIONS, provenance=PROVENANCE)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])), sort_keys=True))
