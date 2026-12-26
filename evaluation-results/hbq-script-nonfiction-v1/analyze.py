"""Analyze a complete public projection after local receipt verification."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import mean
import sys

from design import canonical, digest, packets, plan, STATES

PLAN = "ae871a85403d6d9144a75a983a6a73ca2b6346c5af907277143e90a970b809b6"
PASS = {"YES": 1, "NO": 0}


def decode(data):
    design = plan()
    if data["plan"] != PLAN or digest(canonical(design)) != PLAN:
        raise ValueError("Changed design")
    results = {}
    for row, (job, _, text) in zip(data["rows"], packets(), strict=True):
        slot = tuple(job["slot"])
        if row["slot"] != job["slot"] or row["prompt_sha256"] != job["prompt_sha256"]:
            raise ValueError("Request mismatch")
        scores = row["scores"]
        direct = slot[-1] == "direct"
        if direct:
            if (set(scores) != {"rating", "line"} or type(scores["rating"]) is not int
                    or not 1 <= scores["rating"] <= 7):
                raise ValueError("Invalid rating")
        elif (set(scores) != {f"q{j}" for j in range(1, 13)}
              or any(set(x) != {"state","line"} or x["state"] not in STATES for x in scores.values())):
            raise ValueError("Invalid packet")
        for x in ([scores] if direct else scores.values()):
            if type(x["line"]) is not int or not 1 <= x["line"] <= len(text.splitlines()):
                raise ValueError("Invalid line")
        results[slot] = scores
    if len(results) != 192:
        raise ValueError("Incomplete study")
    return results, design


def numeric(record, bank, method):
    if method == "direct":
        return record["rating"]
    if method == "target":
        return PASS.get(record["q1"]["state"])
    yes = total = F()
    for j, question in enumerate(bank, 1):
        value = PASS.get(record[f"q{j}"]["state"])
        if value is not None:
            weight = F(str(question["weight"])) if method == "weighted" else 1
            total += weight
            yes += weight * value
    return yes / total if total else None


def estimate(values):
    """Mean over available families and sensitivity dropping one family."""
    available = [x for x in values if x is not None]
    n = len(available)
    if not n:
        return dict(n=0, mean=None, omit_one=None)
    leave = [float((sum(available)-x)/(n-1)) for x in available] if n > 1 else []
    return dict(n=n, mean=float(mean(available)), omit_one=[min(leave),max(leave)] if leave else None)


def target(record):
    if "rating" not in record:
        return record["q1"]["state"]
    return "YES" if record["rating"] >= 5 else "NO" if record["rating"] <= 3 else "UNRESOLVED"


def transition(a, b):
    if a is None or b is None:
        return "missing"
    if a == b:
        return {1:"base_twice", -1:"edit_twice", 0:"tied_twice"}[a]
    if a*b < 0:
        return "flip"
    return "tie_broken" if not a else "became_tied"

def profile(rows, bank, intent, method):
    low, high = (1, 7) if method == "direct" else (0, 1)
    scores = {k:numeric(x, bank, method) for k,x in rows.items()}
    result = {}
    endpoints = []
    for t in range(2):
        vals = [x for (r,_,_),x in scores.items() if r == t and x is not None]
        endpoints.append(dict(assessed=len(vals), floor=vals.count(low), ceiling=vals.count(high)))
    drifts = []
    for n in range(8):
        for v in range(2):
            a,b = [scores[t,n,v] for t in range(2)]
            if a is not None and b is not None:
                drifts.append(abs(a-b))
    result.update(endpoints=endpoints, repeat_pairs=len(drifts), changed=sum(d != 0 for d in drifts),
                  mean_abs_drift=float(mean(drifts)) if drifts else None)
    for kind in ("loss","preserve"):
        changes = []
        states = Counter()
        for n in range(8):
            if intent[n] != kind:
                continue
            pair = []
            for t in range(2):
                a,b = scores[t,n,0], scores[t,n,1]
                pair.append(None if a is None or b is None else b-a)
            states[transition(*(None if d is None else (d < 0)-(d > 0) for d in pair))] += 1
            changes.append(pair)
        passes = []
        for diffs in zip(*changes):
            present = [x for x in diffs if x is not None]
            row = dict(base_higher=sum(x < 0 for x in present), edit_higher=sum(x > 0 for x in present),
                       tied=present.count(0), missing=len(diffs)-len(present))
            if kind == "loss":
                row["credit"] = estimate([None if x is None else 1 if x < 0 else 0 if x > 0 else F(1,2)
                                          for x in diffs])
            else:
                row["edit_minus_base"] = [float(x) if x is not None else None for x in diffs]
                row["absolute_change"] = estimate([abs(x) if x is not None else None for x in diffs])
            passes.append(row)
        result[kind] = dict(passes=passes, transitions=states)
    return result


def analyze(data):
    panel, design = decode(data)
    output = {}
    for form, bank in design["questions"].items():
        intent = design["intent"][form]
        methods, success = {}, {}
        for arm in design["schema"]:
            rows = {(t,n,v):x for (t,f,n,v,a),x in panel.items() if f == form and a == arm}
            states = {k:target(x) for k,x in rows.items()}
            changes = Counter((states[0,n,v],states[1,n,v]) for n in range(8) for v in range(2))
            success[arm] = [int(all(states[t,n,0] == "YES" and
                                    states[t,n,1] == ("NO" if kind == "loss" else "YES")
                                    for t in range(2))) for n,kind in enumerate(intent)]
            modes = ("direct",) if arm == "direct" else ("target","equal","weighted")
            methods[arm] = dict(
                transitions={a+"->"+b:c for (a,b),c in changes.items()},
                success=success[arm], overall=estimate(success[arm]),
                by_intent={kind:estimate([s for s,k in zip(success[arm],intent) if k == kind])
                           for kind in ("loss","preserve")},
                profiles={m:profile(rows, bank, intent, m) for m in modes})
            if arm != "direct":
                methods[arm]["packet_states"] = Counter(
                    x["state"] for row in rows.values() for x in row.values())
                methods[arm]["question_repeats"] = {}
                for j, question in enumerate(bank, 1):
                    transitions = Counter()
                    for n in range(8):
                        for v in range(2):
                            a,b = [rows[t,n,v][f"q{j}"]["state"] for t in range(2)]
                            transitions[a+"->"+b] += 1
                    methods[arm]["question_repeats"][question["id"]] = transitions
        delta = {k:estimate([a-b for a,b in zip(success["audit"],success[k],strict=True)])
                 for k in ("registry","direct")}
        changes = {}
        for j in range(1,13):
            pairs = Counter()
            for t in range(2):
                for n in range(8):
                    for v in range(2):
                        a,b = [panel[t,form,n,v,arm][f"q{j}"]["state"] for arm in ("registry","audit")]
                        if a != b:
                            pairs[a+"->"+b] += 1
            changes[bank[j-1]["id"]] = pairs
        hit = {kind:sum(x for x,k in zip(success["audit"],intent) if k == kind)
               for kind in ("loss","preserve")}
        passed = (hit["loss"] >= 3 and hit["preserve"] == 4
                  and sum(success["audit"]) > sum(success["registry"])
                  and sum(success["audit"]) >= sum(success["direct"]))
        output[form] = dict(methods=methods, audit_minus=delta, registry_to_audit=changes,
                            decision="advance for testing" if passed else "do not advance")
    return output


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), indent=2, sort_keys=True,
                     allow_nan=False))
