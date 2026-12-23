"""Transfer the exposed PsychDepth question sets to retained HANNA grades."""
import ast
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from rank_stability import HERE, HBQ, summarize, ranges, sign
from score_stages import load_reports, stages, PROVENANCE


def facets():
    source = HERE.parent / "psychdepth-strategy-20261223" / "facets.py"
    raw = source.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != "7ab558aafb19c04d5e04d0142f75448dc72eaa1fd408f7e1620281b481b51008":
        raise ValueError("Question selection changed")
    # Read only the literal, without importing the other study's private loader.
    tree = ast.parse(raw)
    value, = [node.value for node in tree.body if isinstance(node, ast.Assign)
              and any(isinstance(t, ast.Name) and t.id == "FACETS" for t in node.targets)]
    return [[module+"."+k for k in keys] for module,keys in ast.literal_eval(value).items()]


def project(report, areas, coverage):
    bank = {q["question_id"]:q["verdict"] for d in report["domains"] for q in d["questions"]}
    scores = []
    total = Counter()
    for area in areas:
        states = Counter(bank[key] for key in area)
        total.update(states)
        n = states["YES"]+states["NO"]
        if not n:
            raise ValueError("Unassessed facet")
        scores.append(F(states["YES"],n))
    coverage.update(total)
    effect, = [d for d in report["domains"] if d["domain_id"] == "effect" and d["active"]]
    return dict(pooled=F(total["YES"],total["YES"]+total["NO"]),
                balanced=sum(scores)/3, effect=F(effect["score"]["observed"])/F(effect["nominal_points"]))


def analyze(root, contract):
    panel,prompts,groups,human,reports = load_reports(root,contract)
    areas = facets()
    out = {}
    for cohort,items in groups.items():
        stages(items,reports,human,panel,prompts)  # admission, final score and strict reference checks
        coverage = Counter()
        rows = {i:[project(reports[i,t],areas,coverage) for t in range(5)] for i in items}
        clusters = sorted({prompts[i] for i in items})
        arms = {}
        for k in ("pooled","balanced","effect"):
            scores = {i:[v[k] for v in rows[i]] for i in items}
            stats = summarize(items,scores,human,(0,1))
            labels = {-1:"wrong", 0:"tie", 1:"correct"}
            shifts = Counter()
            for a,b in combinations(sorted(items,key=human.get),2):
                for t in range(5):
                    before = labels[sign(panel[HBQ][b][t]-panel[HBQ][a][t])]
                    after = labels[sign(scores[b][t]-scores[a][t])]
                    shifts[before+"->"+after] += 1
            omitted, gaps = [], []
            for p in clusters:
                keep = [i for i in items if prompts[i]!=p]
                sub = summarize(keep,scores,human,(0,1))["metrics"]
                base = summarize(keep,panel[HBQ],human,(0,100))["metrics"]
                omitted.append(sub)
                gaps.append({m:sub[m]-base[m] for m in sub})
            arms[k] = dict(stats, from_cwr=shifts, omit_prompt_range=ranges(omitted),
                           omit_prompt_range_minus_cwr=ranges(gaps))
        out[cohort] = dict(stories=len(items),prompt_groups=len(clusters),coverage=coverage,arms=arms)
    return dict(provenance=PROVENANCE,cohorts=out)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])), indent=2, sort_keys=True, allow_nan=False))
