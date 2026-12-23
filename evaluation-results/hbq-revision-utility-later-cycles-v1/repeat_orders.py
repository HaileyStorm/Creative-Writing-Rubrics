"""Compare fixed-order repeats, order swaps and scalar discrimination on saved P5 data."""
import hashlib
import json
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path


def read(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Wrong retained input")
    return json.loads(data)


def value(record):
    return Fraction(record["numerator"], record["denominator"])


def summarize(projection, admitted):
    scores = {}
    contrasts = defaultdict(dict)
    labels = {}
    for r in projection["matched_scalar_contrasts"]:
        form, cycle, metric = r["form"], r["cycle"], r["instrument"]
        labels[frozenset((r["left"], r["right"]))] = r["comparison"]
        for side in ("left", "right"):
            key = form, metric, r[side], cycle
            score = value(r[side + "_score"])
            if scores.setdefault(key, score) != score:
                raise ValueError("Conflicting arm score")
        delta = value(r["native_delta_left_minus_right"])
        contrasts[form, metric, r["comparison"]][cycle] = (delta > 0) - (delta < 0)

    expected = {(r["root"], r["form"], r["cycle"], r["comparison"], order): value(r[order])
                for r in projection["pair_cycle_diagnostics"] for order in ("AB", "BA")}
    choices = defaultdict(dict)
    sources = {}
    threads = set()
    for row in admitted:
        q = row["request"]
        if q["arm"] != "pairwise" or q["endpoint"] != "sol":
            continue
        pair = q["pair_interventions"]
        form, cycle, order = q["form"], q["repeat"], q["orientation"]
        label = labels[frozenset(pair)]
        key = q["group_id"], form, cycle, label, order
        if key not in expected:
            continue
        display = pair if order == "AB" else pair[::-1]
        for s in q["sources"]:
            arm = display["AB".index(s["side"])]
            if sources.setdefault((form, arm), s["sha256"]) != s["sha256"]:
                raise ValueError("Changed source across orders or cycles")
        winner = row["response"]["winner"]
        chosen = display["AB".index(winner)]
        if (winner not in ("A", "B") or int(chosen == pair[1]) != expected[key]
                or not row["tools_off"] or not row["native_and_semantic_admitted"]):
            raise ValueError("Choice differs from admitted projection")
        choices[form, label][cycle, order] = (chosen, winner)
        threads.add(row["native_thread_id"])
    if len(threads) != 36 or len(sources) != 9 or len(scores) != 72:
        raise ValueError("Incomplete matches")

    result = {}
    for form in ("story", "poem", "excerpt"):
        direct = {}
        for label in sorted(labels.values()):
            table = choices[form, label]
            direct[label] = {
                "fixed_order_same_arm": sum(table[1, o][0] == table[2, o][0] for o in ("AB", "BA")),
                "swapped_same_arm": sum(table[c, "AB"][0] == table[c, "BA"][0] for c in (1, 2)),
                "both_first": sum(table[c, "AB"][1] == table[c, "BA"][1] == "A" for c in (1, 2)),
            }
        scalar = {}
        for metric, bounds in {"hbq": (0, 100), "holistic": (1, 7), "compact": (1, 5),
                               "preservation": (0, 4)}.items():
            pairs = [(scores[form, metric, arm, 1], scores[form, metric, arm, 2])
                     for f, arm in sources if f == form]
            signs = [contrasts[form, metric, label] for label in labels.values()]
            scalar[metric] = {
                "floor": sum(x == bounds[0] for p in pairs for x in p),
                "ceiling": sum(x == bounds[1] for p in pairs for x in p),
                "absolute_drift_sum": float(sum(abs(a - b) for a, b in pairs)),
                "unchanged": sum(a == b for a, b in pairs),
                "persistent_tie": sum(d[1] == d[2] == 0 for d in signs),
                "tie_transition": sum((d[1] == 0) != (d[2] == 0) for d in signs),
                "stable_strict": sum(d[1] * d[2] > 0 for d in signs),
                "reversal": sum(d[1] * d[2] < 0 for d in signs),
            }
        result[form] = {"direct": direct, "scalar": scalar, "exception": form == "excerpt"}
    return result


if __name__ == "__main__":
    saved = read(sys.argv[1], "2f88903fcfde06105490f79b2eb34f17c121bea81edc4a8a759d94d214295f95")
    records = read(sys.argv[2], "baac74c2b52433061b5df46bd834b5dd0b48b6734a08df0e4a2bf63d82829078")
    print(json.dumps(summarize(saved, records), indent=2, sort_keys=True))
