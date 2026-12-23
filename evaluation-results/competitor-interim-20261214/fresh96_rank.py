"""Historical Fresh96: rank two items within each prompt on each reader axis."""
import base64
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import fmean
import sys

DIMS = ("Relevance", "Coherence", "Empathy", "Surprise", "Engagement", "Complexity")
ARMS = ("candidate-102cc7f06c9a99a7", "broader-nextwave-20-missing_evidence_not_no-referent-evidence")
PINS = {
    "schedule": "f988ce4aaf496d80dd61be8cf2aaa5a4b5e04a689fdbf4011a53f43726b52997",
    "sol": "8f881c2f655cc454764d42a816865c2439f0dfd543742bf4fb083a835a8223b0",
    "grok": "0049b04bdd29560a468be78c8b3c4d9bf979914cf1c77aded839100465b4eeb5",
}


def check(ok):
    if not ok:
        raise ValueError("Unexpected Fresh96 input or historical result")


def read(path, name):
    data = Path(path).read_bytes()
    check(sha256(data).hexdigest() == PINS[name])
    return json.loads(data)["cells"]


def decode(cell, key):
    data = base64.b64decode(cell[key + "_base64"], validate=True)
    check(sha256(data).hexdigest() == cell[key + "_sha256"])
    return data


def direction(pair):
    a, b = pair
    return (a > b) - (a < b)


def summarize(groups, scores, targets):
    errors, ranks = [], []
    for pair in groups:
        errors.append(fmean(abs(scores[i][d] - targets[i][d]) for i in pair for d in DIMS))
        ranks.append([direction([scores[i][d] for i in pair]) for d in DIMS])
    return errors, ranks


def counts(values):
    freq = Counter(values)
    return dict(correct=freq[1], tied=freq[0], wrong=freq[-1],
                credit=(freq[1] + freq[0]/2)/len(values) if values else None)


def contrast(errors, votes, draws):
    def measure(ix):
        return (fmean(errors[i] for i in ix),
                fmean(v for i in ix for v in votes[i]))
    samples = [measure(ix) for ix in draws]
    result = {}
    for j, key in enumerate(("mae", "credit")):
        ordered = sorted(row[j] for row in samples)
        result[key] = dict(delta=measure(range(len(errors)))[j],
                           interval=[ordered[99], ordered[3899]])
    return result


def main(schedule, sol, grok):
    plan = {r["cell_id"]: r for r in read(schedule, "schedule")}
    by_group, targets = defaultdict(set), {}
    for row in plan.values():
        item = row["item_id"]
        by_group[row["prompt_group_id"]].add(item)
        check(targets.setdefault(item, row["target"]) == row["target"])
    groups = [sorted(pair) for pair in by_group.values()]
    check(len(plan) == 64 and len(targets) == 32 and len(groups) == 16 and all(len(p)==2 for p in groups))
    _, truth = summarize(groups, targets, targets)
    check(all(any(row) for row in truth))
    rng = Random(20261223)
    draws = [rng.choices(range(16), k=16) for _ in range(4000)]
    result = dict(source_sha256=PINS, strict=sum(bool(x) for row in truth for x in row))
    orders = {}
    for judge, path in (("sol", sol), ("grok", grok)):
        cells = read(path, judge)
        published = json.loads((Path(__file__).resolve().parent.parent /
            f"hbq-human-alignment-optimizer-v10-fresh96-confirmation-{judge}-result-v1" /
            "result.json").read_bytes())
        check(published["source"]["collector_sha256"] == PINS[judge])
        if judge == "sol":
            admissions = Counter(c["admission"] for c in cells)
            check(admissions == {"normal_execution_receipt": 63,
                                 "reconciled_terminal_final_message": 1})
            result["sol_admissions"] = dict(admissions)
        scores, uncovered, seen = defaultdict(dict), Counter(), set()
        for cell in cells:
            key = cell["source_cell_id" if judge == "sol" else "cell_id"]
            check(key not in seen)
            seen.add(key)
            row = plan[key]
            check(decode(cell, "payload") == decode(row, "payload"))
            if judge == "sol":
                out = json.loads(decode(cell, "final_response"))
                check(out == cell["human_score_projection"])
            else:
                out = json.loads(decode(cell, "native_response"))["structuredOutput"]
            arm = row["candidate_id"]
            scores[arm][row["item_id"]] = out["scores"]
            uncovered[arm] += sum(not out["coverage"][d] for d in DIMS)
        check(seen == set(plan) and set(scores) == set(ARMS))
        table, stats = {}, {}
        for name, arm in zip(("baseline", "child20", "constant3"), (*ARMS, None)):
            data = scores[arm] if arm else {i: dict.fromkeys(DIMS, 3) for i in targets}
            errors, ranks = summarize(groups, data, targets)
            if arm:
                metric = published["metrics"][ARMS.index(arm)]
                check(metric["candidate_id"] == arm and
                      abs(metric["equal_group_mae"] - fmean(errors)) < 1e-12)
            orders[judge, name] = ranks
            votes = [[t*r for t, r in zip(ts, rs) if t] for ts, rs in zip(truth, ranks)]
            stats[name] = errors, votes
            values = [s[d] for s in data.values() for d in DIMS]
            table[name] = dict(mae=fmean(errors), **counts(sum(votes, [])),
                               uncovered=uncovered[arm] if arm else None,
                               floor=values.count(0), ceiling=values.count(5),
                               near_floor=sum(v <= .5 for v in values),
                               near_ceiling=sum(v >= 4.5 for v in values))
        ce, cv = stats["child20"]
        for other in ("baseline", "constant3"):
            be, bv = stats[other]
            table["child20_minus_"+other] = contrast(
                [a-b for a,b in zip(ce,be)],
                [[(a-b)/2 for a,b in zip(x,y)] for x,y in zip(cv,bv)], draws)
        result[judge] = table
    for name in ("baseline", "child20"):
        pairs = [(a,b) for x,y in zip(orders["sol",name], orders["grok",name])
                 for a,b in zip(x,y)]
        result["between_judges_"+name] = dict(
            same_strict=sum(a*b == 1 for a,b in pairs), reversed=sum(a*b == -1 for a,b in pairs),
            both_tied=sum(a == b == 0 for a,b in pairs),
            one_tied=sum(bool(a) != bool(b) for a,b in pairs))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
