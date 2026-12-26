"""Offline Fresh88 sensitivity on saved confirmation outputs only."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "hbq-human-alignment-optimizer-v5-f20-confirmation-"
GROK = ROOT/(PREFIX+"grok-replay-v2-native-json-normalization")
SOL = ROOT/(PREFIX+"sol-reconcile-v3-final-message")
BASE = "candidate-102cc7f06c9a99a7"
CHILD = "broader-nextwave-13-missing_evidence_not_no"
METHODS = ("baseline", "descendant")
JUDGES = ("grok", "sol")
SEED = 20261226


def sol_answer(folder, cell, digest):
    files = ["prepared.json", "outbound-payload.json", "responses/batch-0001.attempt-0001.events.jsonl",
             "responses/batch-0001.attempt-0001.message.json"]
    recovered = cell["cell_id"] == "confirmation-8875e0bccbe6b6e2"
    if not recovered:
        files += ["execution-receipt.json", "raw-codex-final-response.bin", "raw-codex-events.bin"]
    data = [(folder/k).read_bytes() for k in files]
    for raw in data:
        digest.update(sha256(raw).digest())
    frozen = json.loads(data[0])["cell"]
    if (frozen["source_cell_id"] != cell["cell_id"] or frozen["cell_id"] != folder.name
            or sha256(data[1]).hexdigest() != cell["payload_sha256"]
            or any(frozen[k] != cell[k] for k in ("item_id","candidate_id","prompt_group_id","target","payload_base64"))):
        raise ValueError("Sol prompt mismatch")
    answer = json.loads(data[3])
    if recovered:
        events = list(map(json.loads, data[2].splitlines()))
        if ([e["type"] for e in events[:2]] != ["thread.started","turn.started"]
                or events[-1]["type"] != "turn.completed" or events[-2]["item"]["text"].encode() != data[3]):
            raise ValueError("Sol terminal sequence mismatch")
        for e in events[2:-2]:
            if e["item"]["type"] == "agent_message":
                interim = json.loads(e["item"]["text"])
                if any(interim["coverage"].values()) or any(interim["scores"].values()):
                    raise ValueError("Unexpected interim answer")
    else:
        receipt = json.loads(data[4])
        if (receipt["cell"] != frozen or receipt["human_score_projection"] != answer
                or data[5] != data[3] or data[6] != data[2]
                or sha256(data[5]).hexdigest() != receipt["final_response_sha256"]
                or sha256(data[6]).hexdigest() != receipt["raw_events_sha256"]):
            raise ValueError("Sol answer mismatch")
    if set(answer["coverage"]) != set(cell["target"]) or (recovered and not all(answer["coverage"].values())):
        raise ValueError("Incomplete Sol answer")
    return answer

def inputs(freeze, grok, sol, collector):
    api = runpy.run_path(str(GROK/"study.py"))
    cells = api["_schedule"](freeze)["cells"]
    raw = collector.read_bytes()
    if sha256(raw).hexdigest() != api["COLLECTOR_SHA256"] or cells != api["_schedule"](grok)["cells"]:
        raise ValueError("Different collector or schedule")
    saved = json.loads(raw)
    records = {r["cell_id"]: r for r in saved["cells"]}
    sol_digest = sha256()
    groups = defaultdict(dict)
    for cell in cells:
        key = cell["cell_id"]
        _, response, identity, _ = api["_receipt"](grok/key, records[key], cell,
            saved["authorization_acknowledgement_sha256"], saved["route"], saved["route_evidence"])
        g = api["_response"](response, identity)
        s = sol_answer(sol/("confirmation-sol-"+key), cell, sol_digest)
        dims = api["DIMENSIONS"]
        target = tuple(F(str(cell["target"][k])).limit_denominator(3) for k in dims)
        if any(float(t)!=cell["target"][k] for t,k in zip(target,dims)):
            raise ValueError("Non-third reference")
        item = groups[cell["prompt_group_id"]].setdefault(
            cell["item_id"], {"reader":target, "complete":True, "id":cell["item_id"]})
        name = METHODS[(BASE,CHILD).index(cell["candidate_id"])]
        if target != item["reader"] or ("sol",name) in item:
            raise ValueError("Mismatched pairing")
        item["covered",name] = (g["coverage_complete"], all(s["coverage"].values()))
        item["complete"] &= all(item["covered",name])
        for judge, scores in zip(JUDGES, (g["scores"],s["scores"])):
            item[judge,name] = tuple(F(str(scores[k])) for k in dims)
    if (sol_digest.hexdigest() != "47e329c8ff7875835056cbd47e8ba4a1089ea1cbd683a1c8eed1c1f9e86c8408"
            or len(groups)!=8 or sum(map(len,groups.values()))!=19):
        raise ValueError("Different retained evidence")
    public = [{r["candidate_id"]:r["group_mae"] for r in json.loads((GROK/"result.json").read_bytes())["metrics"]},
              json.loads((SOL/"result.json").read_bytes())["group_mae"]]
    for judge, published in zip(JUDGES, public):
        for method, candidate in zip(METHODS, (BASE,CHILD)):
            for group, items in groups.items():
                if abs(mae(items.values(), (judge,method))-published[candidate][group])>1e-12:
                    raise ValueError("Published MAE differs")
    return [list(g.values()) for g in groups.values()]


def mae(items, key):
    return float(sum(abs(x-y) for r in items for x,y in zip(r[key],r["reader"]))/(6*len(items)))

def estimate(values):
    x = np.array(values)
    draws = np.random.default_rng(SEED).choice(x, size=(10000,len(x))).mean(axis=1)
    omit = (x.sum()-x)/(len(x)-1)
    return dict(point=float(x.mean()), ci95=np.percentile(draws,[2.5,97.5]).tolist(),
                omit=[float(omit.min()),float(omit.max())])


def orders(a,b,average):
    if average:
        return [int(sum(a)>sum(b))-int(sum(a)<sum(b))]
    return [int(x>y)-int(x<y) for x,y in zip(a,b)]


def measure(groups):
    items = [r for g in groups for r in g]
    out = {}
    for idx, judge in enumerate(JUDGES):
        scores = {}
        for m in METHODS:
            v = [x for r in items for x in r[judge,m]]
            scores[m] = dict(floor=v.count(0), ceiling=v.count(5),
                             incomplete=sum(not r["covered",m][idx] for r in items))
        out[judge] = scores
    for average, target in ((False,"dimensions"),(True,"mean")):
        truth = [np.array([x for a,b in combinations(g,2)
                           for x in orders(a["reader"],b["reader"],average)]) for g in groups]
        ref = np.concatenate(truth)
        cross = {}
        for m in METHODS:
            directions = []
            for judge in JUDGES:
                ranks = [np.array([x for a,b in combinations(g,2)
                                   for x in orders(a[judge,m],b[judge,m],average)]) for g in groups]
                pred = np.concatenate(ranks)
                directions.append(pred)
                credit = [.5+.5*float((r*t).sum())/np.count_nonzero(t)
                          for r,t in zip(ranks,truth) if t.any()]
                out[judge][m][target] = dict(correct=int(sum(pred*ref>0)), wrong=int(sum(pred*ref<0)),
                    tied=int(sum((pred==0)&(ref!=0))), groups=len(credit), credit=estimate(credit), raw=credit)
            a,b = directions
            same = a*b>0
            cross[m] = dict(stable=int(sum(same)), reversed=int(sum(a*b<0)),
                one_tie=int(sum((a==0)^(b==0))), both_tied=int(sum((a==0)&(b==0))),
                right_twice=int(sum(same & (a*ref>0))), wrong_twice=int(sum(same & (a*ref<0))))
        out[target] = dict(strict=int(sum(ref!=0)),reference_ties=int(sum(ref==0)),between_judges=cross)
    for judge in JUDGES:
        scores = out[judge]
        for m in METHODS:
            errors = [mae(g,(judge,m)) for g in groups]
            scores[m]["mae"] = dict(estimate(errors), raw=errors)
        gaps = {}
        for key in ("dimensions","mean","mae"):
            x,y = [np.array(scores[m][key].pop("raw")) for m in METHODS]
            gaps[key] = estimate(y-x)
        scores["change"] = gaps
    out["mean_absolute_judge_gap"] = {m:float(sum(abs(x-y) for r in items for x,y in
        zip(r["grok",m],r["sol",m]))/(6*len(items))) for m in METHODS}
    return dict(items=len(items), prompts=len(groups), **out)


def analyze(groups):
    common = [[r for r in g if r["complete"]] for g in groups]
    return dict(all_scores=measure(groups), complete=measure([g for g in common if g]),
                seed=SEED, draws=10000)


if __name__ == "__main__":
    print(json.dumps(analyze(inputs(*map(Path,sys.argv[1:]))), indent=2, sort_keys=True, allow_nan=False))
