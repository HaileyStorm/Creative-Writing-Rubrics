"""Compare retained early whole-work packets without completing a partial bank."""
from collections import Counter
import json
from pathlib import Path
import sys

from admission import PROFILE, read


def leaves(row, request):
    values = row["response"]["verdicts"]
    original = row["original_response"]["verdicts"]
    if (row["logical_sample_id"] != request["logical_sample_id"] or row["new_votes"]
            or [v["question_id"] for v in values] != request["question_ids"]
            or [(v["question_id"], v["verdict"]) for v in values]
            != [(v["question_id"], v["verdict"]) for v in original]):
        raise ValueError("Unmatched response or changed decisions")
    spans = [set() for _ in values]
    for q in row["certificate"]["quotes"]:
        field, i, evidence, j, key = q["field_path"]
        if ((field, evidence, key) != ("verdicts", "evidence", "exact_quote")
                or original[i][evidence][j][key] != q["native_quote"]):
            raise ValueError("Quote does not bind to original verdict")
        if len(q["locations"]) != 1:
            continue
        loc = q["locations"][0]
        if loc["source_id"] == "available":
            if loc["source_sha256"] != row["source_commitments"]["available"]["sha256"]:
                raise ValueError("Different citation source")
            spans[i].add(tuple(loc["source_utf8_byte"]))
    return [(v["verdict"], s, v["confidence"]) for v, s in zip(original, spans, strict=True)]


def measure(pairs):
    transitions, evidence = Counter(), Counter()
    changes = []
    for left, right in pairs:
        for (a, x, c), (b, y, d) in zip(left, right, strict=True):
            if not (0 <= c <= 1 and 0 <= d <= 1):
                raise ValueError("Unexpected confidence scale")
            changes.append(round(d-c, 12))
            transitions[a+"->"+b] += 1
            if not x and not y:
                rel = "neither_located"
            elif not x or not y:
                rel = "first_only" if x else "repeat_only"
            elif x & y:
                rel = "same_span"
            elif any(max(i, k) < min(j, l) for i, j in x for k, l in y):
                rel = "overlap_only"
            else:
                rel = "disjoint"
            evidence[(a if a == b else "changed")+"_"+rel] += 1
    return dict(packets=len(pairs), matched=transitions.total(), transitions=transitions,
                citations=evidence, confidence=dict(up=sum(v > 0 for v in changes),
                down=sum(v < 0 for v in changes), same=changes.count(0),
                mean_absolute_change=round(sum(map(abs, changes))/len(changes), 6),
                max_absolute_change=max(map(abs, changes))))


def analyze(root):
    profile = read(root/"profile.json", PROFILE)
    inventory = read(root/"private/inventory.json", profile["inventory_sha256"])
    ledger = read(root/"private/ledger.json", profile["private_ledger_sha256"])
    records = {v["request_sha256"]: v for v in ledger}
    items = {}
    for item in inventory:
        r = item["request"]
        if (r["contract"], r["endpoint"], r["arm"]) != ("whole_work_baseline", "sol", "hbq"):
            continue
        items[r["work_id"], r["repeat"], r["batch"]] = item
    work, = {w for w, t, _ in items if t == 1}
    pairs, strict, questions = [], [], []
    missing = Counter()
    for k in range(1, 29):
        first, second = (items[work, t, k] for t in (0, 1))
        a, b = first["request"], second["request"]
        differing = {key for key in a.keys() | b.keys() if a.get(key) != b.get(key)}
        if differing != {"endpoint_ordinal", "logical_sample_id", "ordinal", "repeat", "request_sha256"}:
            raise ValueError("Request conditions or repeat identity differ")
        questions.extend(a["question_ids"])
        if first["state"] != "accepted" or second["state"] != "accepted":
            missing[first["state"]+"->"+second["state"]] += len(a["question_ids"])
            continue
        l, r = records[a["request_sha256"]], records[b["request_sha256"]]
        if l["source_commitments"] != r["source_commitments"]:
            raise ValueError("Different source commitments")
        pair = leaves(l, a), leaves(r, b)
        pairs.append(pair)
        if first["strict_state"] == second["strict_state"] == "accepted":
            strict.append(pair)
    if len(questions) != 219 or len(set(questions)) != 219:
        raise ValueError("Unexpected historical bank")
    return dict(profile_sha256=PROFILE, planned=len(questions), projected_missing=missing,
                strict=measure(strict), projected=measure(pairs))


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), indent=2, sort_keys=True))
