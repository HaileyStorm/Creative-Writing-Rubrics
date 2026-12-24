"""Join advice on originals to earlier issue judgments and blind whole-edit comparisons."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import sys

from design import TARGETS, TRIPLES, METHODS, base, canonical, digest, pinned, plan

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.pairwise_order_v1 import reconcile_revision_orders


def outcomes():
    targets = json.loads(pinned(TARGETS/"result.json",
        "265f2ad944011170c43a03cf06fa59b0f06201d62d90cc200c3d42834763ddc9"))
    blind = json.loads(pinned(TRIPLES/"result.json",
        "d44a9627d35e218d0d6fc30f921b3490a038f2b38da707162d2f68e179216763"))
    issues = defaultdict(list)
    for row, spec in zip(targets["rows"], base["plan"]()["slots"], strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Different target comparison")
        root, form, first, _ = row["slot"]
        if form == "excerpt":
            continue
        for arm, item in zip(spec["target_arms"], row["results"], strict=True):
            issues[root,form,item["number"],arm].append(item["X" if arm == first else "Y"])
    orders = defaultdict(dict)
    for row in blind["rows"]:
        root, form, first, repeat = row["slot"]
        if form == "excerpt":
            continue
        choice = {"X":"A", "Y":"B", "tie":"TIE", "unclear":"CANNOT_ASSESS"}[row["choice"]]
        orders[root,form][first, repeat] = dict(choice=choice, A=row["X"], B=row["Y"])
    if (len(issues) != 31 or any(len(v) != 2 for v in issues.values())
            or len(orders) != 8 or any(len(v) != 4 for v in orders.values())):
        raise ValueError("Incomplete historical panel")
    edits, comparisons = {}, {}
    for (root, form), slots in sorted(orders.items()):
        report = reconcile_revision_orders(slots["cwr",0], slots["generic",0],
            forward_repeat=slots["cwr",1], reverse_repeat=slots["generic",1])
        improving = report["consistent_improvements"]
        winner = report["preference"]["status"]
        for arm, side in (("cwr","ORIGINAL_A"), ("generic","ORIGINAL_B")):
            edits[root,arm] = side in improving
        comparisons[root] = dict(form=form, preference=winner, improvements=improving)
    return issues, edits, comparisons


def advice(data):
    p = plan()
    if data["plan"] != digest(canonical(p)) or len(data["rows"]) != 32:
        raise ValueError("Expected complete triage projection")
    decisions = defaultdict(list)
    for row, spec in zip(data["rows"], p["schedule"], strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Different triage prompt")
        t, root, form, arm = row["slot"]
        items = row["result"]["results"]
        if len(items) != spec["count"]:
            raise ValueError("Missing proposal")
        for i, item in enumerate(items, 1):
            key = root, form, i, arm
            if (item["number"] != i or item["decision"] not in ("change", "keep", "unsure")
                    or len(decisions[key]) != t):
                raise ValueError("Unexpected decision")
            decisions[key].append(item["decision"])
    return dict(decisions)


def summarize(issues, edits, votes):
    counts = {k: Counter() for k in ("all", "none", *METHODS)}
    per_root = defaultdict(lambda: defaultdict(list))
    by_edit = defaultdict(list)
    repeated = {k: Counter() for k in METHODS}
    for (root, form, i, source), pair in issues.items():
        gain = int(pair == ["better"]*2) - int(pair == ["worse"]*2)
        actions = dict(all=True, none=False)
        for method in METHODS:
            x, y = votes[root,form,i,method]
            actions[method] = x == y == "change"
            repeated[method][x+"_"+y] += 1
        by_edit[root,source].append(actions)
        for k, act in actions.items():
            c = counts[k]
            c["accepted" if act else "declined"] += 1
            if gain > 0:
                c["retained_gain" if act else "missed_gain"] += 1
            elif gain < 0:
                c["retained_harm" if act else "avoided_harm"] += 1
            per_root[root][k].append(gain if act else 0)
    means = {}
    for k, c in counts.items():
        scores = [F(sum(d[k]),len(d[k])) for d in per_root.values()]
        means[k] = scores
        for key, proposals in by_edit.items():
            active = any(v[k] for v in proposals)
            c[("any_" if active else "no_") + ("useful" if edits[key] else "not_consistent")] += 1
    def diff(a, b):
        d = [x-y for x,y in zip(means[a], means[b], strict=True)]
        omit = [(sum(d)-v)/(len(d)-1) for v in d]
        return dict(point=float(sum(d)/len(d)), omit=[float(min(omit)), float(max(omit))])
    return dict(issues=len(issues), drafts=len(per_root), edits=len(by_edit), counts=counts,
                repeat=repeated, net={k: float(sum(v)/len(v)) for k,v in means.items()},
                protect_minus={k:diff("protect", k) for k in ("all", "direct", "none")})


def analyze(data):
    issues, edits, comparisons = outcomes()
    votes = advice(data)
    groups = {"clean": issues}
    for j, names in ((1, ("story", "poem")), (3, ("cwr", "generic"))):
        for name in names:
            groups[name] = {k:v for k,v in issues.items() if k[j] == name}
    result = {name: summarize(g, edits, votes) for name,g in groups.items()}
    clean = result["clean"]
    # Post-hoc sensitivity: how costly must a worsening be to offset lost gains?
    sizes = Counter(k[0] for k in issues)
    selected = {m: set() for m in METHODS}
    missed = avoided = F(0)
    for (root, form, i, _), pair in issues.items():
        for method in METHODS:
            if votes[root,form,i,method] == ["change", "change"]:
                selected[method].add((root, i))
        if (root, i) not in selected["protect"]:
            missed += F(pair == ["better"]*2, sizes[root])
            avoided += F(pair == ["worse"]*2, sizes[root])
    sensitivity = dict(shared_actions=len(selected["direct"] & selected["protect"]),
                       harm_break_even=float(missed/avoided) if avoided else None)
    c = clean["counts"]
    passed = (all(clean["protect_minus"][m]["omit"][0] > 0 for m in ("direct", "all"))
              and 2*c["protect"]["retained_gain"] >= c["all"]["retained_gain"]
              and all(result[f]["protect_minus"]["all"]["point"] >= 0 for f in ("story", "poem")))
    return dict(groups=result, blind_edits=comparisons, screen=passed, exploratory=sensitivity,
                plan=data["plan"], terminal_sha256=data["terminal_sha256"])


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_bytes())), indent=2, sort_keys=True))
