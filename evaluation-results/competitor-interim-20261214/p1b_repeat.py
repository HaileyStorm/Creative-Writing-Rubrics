"""Matched Sol scalar repeats on retained P1b synthetic texts; no quality labels."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

PIN = "9f3c5dec6177694c8053a680fdeb716d34008a9dc289c124323480f874f0e0df"


def endpoints(values, lo, hi):
    band = (hi-lo)/20
    return dict(scores=len(values), distinct=len(set(values)),
                floor=values.count(lo), ceiling=values.count(hi),
                low=sum(x <= lo+band for x in values), high=sum(x >= hi-band for x in values))


def compare(data, form):
    rows = [r for r in data["item_profiles"] if r["form"] == form and r["endpoint"] == "sol"]
    scales = {r["arm"]: r["primary"]["native_scale"] for r in data["scalar_diagnostics"]
              if r["endpoint"] == "sol" and r["form"] == form and r["cycle"] == 0}
    scores = {(r["arm"], r["artifact_id"], r["cycle"]): r["score"] for r in rows}
    initial = sorted({item for _, item, cycle in scores if cycle == 0})
    repeat = sorted({item for _, item, cycle in scores if cycle > 0})
    expected = {(arm, item, cycle) for arm in scales for item in initial
                for cycle in (range(3) if item in repeat else [0])}
    if len(rows) != len(scores) or set(scores) != expected:
        raise ValueError("Unmatched scalar plan")
    common = [i for i in initial if all(scores[a, i, 0] is not None for a in scales)]
    complete = [i for i in repeat if all(scores[a, i, c] is not None for a in scales for c in range(3))]
    cycles = [c for c in range(3) if all(scores[a, i, c] is not None for a in scales for i in repeat)]
    result = {}
    for arm, (lo, hi) in scales.items():
        base = [scores[arm, i, 0] for i in common]
        values = [scores[arm, i, c] for i in complete for c in range(3)]
        gaps = [abs(scores[arm, i, a]-scores[arm, i, b])
                for i in complete for a, b in combinations(range(3), 2)]
        order = []
        for i, j in combinations(repeat, 2):
            signs = []
            for c in cycles:
                x, y = scores[arm, i, c], scores[arm, j, c]
                signs.append((x > y)-(x < y))
            if len(signs) > 1:
                order.append("reversal" if min(signs)<0<max(signs) else
                             "changed_tie" if len(set(signs)) > 1 else
                             "persistent_tie" if not signs[0] else "stable_strict")
        result[arm] = dict(scale=[lo, hi], initial=endpoints(base, lo, hi),
                           initial_ties=sum(x == y for x,y in combinations(base, 2)),
                           available_triples=sum(all(scores[arm,i,c] is not None for c in range(3))
                                                 for i in repeat),
                           matched=endpoints(values, lo, hi), comparisons=len(gaps),
                           identical=gaps.count(0), mean_drift_pct=100*sum(gaps)/len(gaps)/(hi-lo),
                           max_drift_pct=100*max(gaps)/(hi-lo), ranks=order)
    return dict(initial=len(initial), common=len(common), planned_repeats=len(repeat),
                common_triples=len(complete), all_item_cycles=cycles, methods=result)


def main(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Unrecognized retained analysis")
    data = json.loads(raw)
    forms = sorted({r["form"] for r in data["item_profiles"]})
    if any(r["score"] is not None for r in data["item_profiles"]
           if r["endpoint"] == "grok" and r["cycle"] > 0):
        raise ValueError("Unexpected Grok repeats")
    direct = []
    for row in data["pairwise"]["repeat"]:
        states = [o["states"] for o in sorted(data["pairwise"]["order"], key=lambda o: o["cycle"])
                  if (o["form"], o["endpoint"]) == (row["form"], row["endpoint"])]
        direct.append(dict(endpoint=row["endpoint"], form=row["form"], orders_by_cycle=states,
                           planned=row["planned_three_cycle_pairs"],
                           complete=row["complete_three_cycle_consistent_decisions"],
                           comparisons=[{k: p[k] for k in ("cycles", "paired_observed_units", "raw_agreement")}
                                        for p in row["cycle_pairs"]]))
    print(json.dumps(dict(source_sha256=PIN, sol={f: compare(data, f) for f in forms},
                          grok_repeat_scalars=0, pairwise=direct),
                     indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main(sys.argv[1])
