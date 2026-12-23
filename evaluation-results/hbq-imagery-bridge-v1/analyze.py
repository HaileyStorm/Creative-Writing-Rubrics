"""Recount the synthetic contrasts from published projections, not native sessions."""
from collections import Counter
import json
from pathlib import Path

from design import HERE, base, canonical, digest, packets, plan


def collect(data, expected, jobs, prior=False):
    if data["plan"] != digest(canonical(expected)):
        raise ValueError("Plan differs")
    scores = {}
    for row, (spec, _, poem) in zip(data["rows"], jobs, strict=True):
        if row["slot"] != spec["slot"] or row["prompt_sha256"] != spec["prompt_sha256"]:
            raise ValueError("Prompt order differs")
        slot = row["slot"]
        if prior:
            if slot[-1] == "old":
                continue
            slot = [0, *slot[:-1], "remove"]
        result = row["result"]
        if result["quote"] != poem.splitlines()[2]:
            raise ValueError("Not the target line")
        if any(type(result[k]) is not int or not 0 <= result[k] <= 3 for k in ("vivid", "role")):
            raise ValueError("Invalid score")
        scores[tuple(slot)] = result
    return scores

def signs(gaps):
    return ["+" if x > 0 else "-" if x < 0 else "=" for x in gaps]


def describe(scores, arm, blocks, reads):
    rows = []
    for reading in reads:
        def at(b, c, i):
            return scores[reading, b, c, i, arm]

        fixed = [(b, i) for b in blocks for i in range(2)]
        intended = [at(b, i, i) for b, i in fixed]
        crossed = [at(b, 1-i, i) for b, i in fixed]
        by_context = [at(b, i, 1-i) for b, i in fixed]

        def gaps(axis, other):
            return [x[axis] - y[axis] for x, y in zip(intended, other)]

        def minor(group):
            return sum(x["vivid"] >= 2 and x["role"] <= 1 for x in group)

        def endpoints(axis):
            ratings = [x[axis] for x in intended + crossed]
            return [ratings.count(0), ratings.count(3)]

        line = gaps("role", crossed)
        rows.append(dict(line=line, context=gaps("role", by_context),
                         vivid_line=gaps("vivid", crossed),
                         line_signs=dict(Counter(signs(line))),
                         weakest_intended=min(x["role"] for x in intended),
                         vivid_minor=[minor(intended), minor(crossed)],
                         role_endpoints=endpoints("role"), vivid_endpoints=endpoints("vivid")))
    out = {"readings": rows}
    if len(rows) == 2:
        for key in ("line", "context"):
            a, b = [signs(r[key]) for r in rows]
            out[key + "_transitions"] = dict(Counter(x+y for x, y in zip(a, b)))
        for axis in ("vivid", "role"):
            changes = [abs(scores[0, b, c, i, arm][axis] - scores[1, b, c, i, arm][axis])
                       for b in blocks for c in range(2) for i in range(2)]
            out[axis + "_drift"] = dict(equal=changes.count(0), mean=sum(changes)/len(changes),
                                         maximum=max(changes))
    return out


def analyze():
    previous = HERE.parent / "hbq-imagery-swap-v1" / "results.json"
    scores = collect(json.loads(previous.read_bytes()), base["plan"](), base["packets"](), True)
    scores.update(collect(json.loads((HERE / "results.json").read_bytes()), plan(), packets()))
    arms = ("remove", "bridge")
    prior = {arm: describe(scores, arm, (0, 1), [0]) for arm in arms}
    fresh = {arm: describe(scores, arm, (2, 3), [0, 1]) for arm in arms}
    stable = {arm: fresh[arm]["line_transitions"].get("++", 0) for arm in arms}
    # With two lines per block, three stable positives necessarily span both.
    screen = (stable["bridge"] >= 3 and stable["bridge"] > stable["remove"]
              and all(r["weakest_intended"] >= 2 and max(map(abs, r["vivid_line"])) <= 1
                      for r in fresh["bridge"]["readings"]))
    return dict(previous=prior, fresh=fresh, stable_positive=stable, screen=screen)


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
