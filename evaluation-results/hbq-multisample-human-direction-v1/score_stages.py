"""Decompose historical HANNA ranks without rescoring or changing the original verdicts."""
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

from rank_stability import HBQ, HERE, READER, PROFILE, sign

PROVENANCE = "cc7d765690f3d092b53a4d6d6272753c66d603e23afe26c5e3af4427da7f3eda"


def verified_result(cell):
    binding = Path(cell["run_binding_path"])
    root = Path(cell["source_root"])
    arm = cell["arm_id"]
    manifest, result = ("run.json", "score.json") if arm == HBQ else ("pass.json", "result.json")
    expected = root/"runs"/cell["item_id"]/arm/f"run-{cell['repetition']:02d}"/manifest
    if binding != expected or not binding.resolve().is_relative_to(root.resolve()):
        raise ValueError("Unexpected run path")
    records = []
    files = {}
    for path in sorted(binding.parent.rglob("*")):
        if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & 0x400:
            raise ValueError("Redirected evidence")
        if path.is_file():
            raw = path.read_bytes()
            name = path.relative_to(binding.parent).as_posix()
            records.append(dict(path=name, bytes=len(raw), sha256=sha256(raw).hexdigest()))
            if name in (manifest, result):
                files[name] = raw
    encoded = json.dumps(records, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    if (sha256(encoded).hexdigest() != cell["run_tree_sha256"]
            or sha256(files[manifest]).hexdigest() != cell["run_binding_sha256"]):
        raise ValueError("Run tree differs")
    return json.loads(files[result], parse_float=Decimal)


def stages(items, reports, human, panel, prompts):
    values = {}
    domains = {}
    for i in items:
        for t in range(5):
            s = reports[i, t]
            if s["status"] != "SCORED" or s["hard_gate_status"] != "VALID":
                raise ValueError("Unexpected admission or gate")
            base = s["base_score"]["observed"]
            net = base - s["penalty_deduction"]["observed"]
            final = s["final_score"]["observed"]
            if (Fraction(final) != panel[HBQ][i][t] or abs(max(0, net)-final) > Decimal(".0001")
                    or abs(net) <= Decimal(".0001")):
                raise ValueError("Final differs or rounding could change floor classification")
            values[i, t] = dict(base=base, net=net, final=final)
            domains[i, t] = {d["domain_id"]: d["score"]["observed"] for d in s["domains"] if d["active"]}
    pairs = list(combinations(sorted(items, key=human.get), 2))
    if len(set(human[i] for i in items)) != len(items):
        raise ValueError("Expected distinct human aggregates")
    phases, patterns = {}, Counter()
    for name in ("base", "net", "final"):
        ranks = {}
        for a, b in pairs:
            gaps = [values[b, t][name]-values[a, t][name] for t in range(5)]
            if name != "final" and min(map(abs, gaps)) <= Decimal(".0002"):
                raise ValueError("Printed precision may affect an order")
            ranks[a, b] = list(map(sign, gaps))
        outcomes = Counter()
        for row in ranks.values():
            for x, y in combinations(row, 2):
                label = {1:"correct_twice", -1:"wrong_twice", 0:"tied_twice"}[x] if x == y else (
                    "reversal" if x*y else "one_tie")
                outcomes[label] += 1
        signs = [x for r in ranks.values() for x in r]
        phases[name] = dict(correct=signs.count(1), wrong=signs.count(-1), ties=signs.count(0),
                            credit=(signs.count(1)+signs.count(0)/2)/len(signs),
                            unanimous_wrong=sum(sum(r)==-5 for r in ranks.values()),
                            nonpositive_scores=sum(v[name]<=0 for v in values.values()), repeats=outcomes)
    bad = [pair for pair, row in ranks.items() if sum(row)==-5]
    for a, b in pairs:
        for t in range(5):
            patterns["/".join(str(sign(values[b,t][k]-values[a,t][k])) for k in phases)] += 1
    diagnostics = {}
    if bad:
        shared = set.intersection(*(set(pair) for pair in bad))
        subset = [(a,b,t) for a,b in bad for t in range(5)]
        def describe(diffs):
            return dict(lower=sum(x<0 for x in diffs), higher=sum(x>0 for x in diffs),
                        tied=diffs.count(0), mean_gap=float(sum(diffs)/len(diffs)))
        by_domain = {}
        for k in sorted(next(iter(domains.values()))):
            by_domain[k] = describe([domains[b,t][k]-domains[a,t][k] for a,b,t in subset])
        competitors = {}
        for method, scores in panel.items():
            votes = [sign(scores[b][t]-scores[a][t]) for a,b,t in subset]
            competitors[method] = dict(correct=votes.count(1), wrong=votes.count(-1), ties=votes.count(0))
        diagnostics = dict(shared_items=len(shared), same_prompt=sum(prompts[a]==prompts[b] for a,b in bad),
                           omit_one_item_remaining=sorted(sum(i not in p for p in bad) for i in items),
                           domains=by_domain, competitors=competitors,
                           base_wrong=sum(values[b,t]["base"] < values[a,t]["base"] for a,b,t in subset))
    return dict(stories=len(items), phases=phases, base_net_final=patterns, unanimous_final_errors=diagnostics)


def load_reports(root, contract):
    for name, pin in (("analyze.py", READER), ("profile.json", PROFILE)):
        if sha256((HERE/name).read_bytes()).hexdigest() != pin:
            raise ValueError("Reader or profile changed")
    reader = runpy.run_path(str(HERE/"analyze.py"))
    profile = json.loads((HERE/"profile.json").read_bytes())
    panel, prompts, groups, human, _ = reader["load_inputs"](root.resolve(), contract.resolve(), profile)
    raw = (root/"consolidation-provenance.json").read_bytes()
    if sha256(raw).hexdigest() != PROVENANCE:
        raise ValueError("Unexpected historical provenance")
    reports = {}
    for cell in json.loads(raw)["cells"]:
        if cell["arm_id"] == HBQ:
            key = cell["item_id"], cell["repetition"]-1
            if key in reports:
                raise ValueError("Duplicate reading")
            reports[key] = verified_result(cell)
    if set(reports) != {(i,t) for i in human for t in range(5)}:
        raise ValueError("Unexpected historical reading grid")
    return panel, prompts, groups, human, reports


def analyze(root, contract):
    panel, prompts, groups, human, reports = load_reports(root, contract)
    return dict(provenance=PROVENANCE, reader=READER, profile=PROFILE,
                cohorts={k:stages(v,reports,human,panel,prompts) for k,v in groups.items()})


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), sort_keys=True, indent=2, allow_nan=False))
