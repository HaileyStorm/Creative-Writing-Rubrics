"""Apply the predeclared human/GPT list-comparison protocol; emit aggregates only."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from math import sqrt
from pathlib import Path
import re
from statistics import mean, median

import event_schema_audit as schema
import gpt_comparator_audit as gpt
import human_schema_audit as human

ROOT = Path(__file__).parent
PROTOCOL = "54d45b15641f9e09fd8c95053e942e6394dc459bb7f239b83ffa77b9ff43cb6e"
GPT_MANIFEST = "20eff9ac6cfcb725a14f93064240691da602fd657276d57a8152a70a892cde1c"


def verify(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Pinned input changed")
    return raw


def jaccard(a, b):
    union = a | b
    return len(a & b) / len(union) if union else None


def symmetric(edges):
    return {tuple(sorted(p)) for p in edges}


def degrees(edges, nodes):
    values = {node: 0 for node in nodes}
    for a, b in symmetric(edges):
        values[a] += 1
        values[b] += 1
    return [values[node] for node in sorted(nodes)]


def correlation(a, b):
    ma, mb = mean(a), mean(b)
    aa = sum((x-ma)**2 for x in a)
    bb = sum((x-mb)**2 for x in b)
    return sum((x-ma)*(y-mb) for x, y in zip(a, b, strict=True)) / sqrt(aa*bb) if aa and bb else None


def summaries(pairs, nodes):
    methods = {"directed_jaccard": [], "undirected_jaccard": [], "degree_pearson": []}
    attempted = 0
    for a, b in pairs:
        attempted += 1
        vals = {"directed_jaccard": jaccard(a, b), "undirected_jaccard": jaccard(symmetric(a), symmetric(b)),
                "degree_pearson": correlation(degrees(a, nodes), degrees(b, nodes))}
        for name, value in vals.items():
            if value is not None:
                methods[name].append(value)
    result = {}
    for name, values in methods.items():
        result[name] = {"attempted": attempted, "defined": len(values), "undefined": attempted-len(values),
                        "mean": mean(values) if values else None, "median": median(values) if values else None,
                        "range": [min(values), max(values)] if values else None}
    return result


def main():
    global ROOT
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ROOT = args.inputs
    verify(ROOT / "COMPARATOR-PROTOCOL-v1.md", PROTOCOL)
    gpt_manifest = json.loads(verify(ROOT / "gpt4-comparator-manifest.json", GPT_MANIFEST))["files"]
    human_manifest = json.loads(verify(ROOT / "human-reference-manifest.private.json", human.MANIFEST))["files"]
    if len(gpt_manifest) != 15 or len(human_manifest) != 24:
        raise ValueError("Unexpected inventory")
    domains = {}
    for story, (filename, pin) in schema.PINS.items():
        rows = schema.load_rows(ROOT / filename, pin)
        domains[story] = ({gpt.integer(r["A"]) for r in rows}, {gpt.integer(r["B"]) for r in rows})
    gt = {story: [] for story in domains}
    ht = {story: [] for story in domains}
    excluded = {story: Counter() for story in domains}
    duplicates = Counter()
    for item in gpt_manifest:
        match = re.fullmatch(r"gpt-4_ptv5_stv(4003|4004|4014)_trial([1-5])\.xlsx", item["name"])
        if not match:
            raise ValueError("Unexpected GPT file")
        story = match.group(1)
        path = ROOT / "gpt4-comparator" / item["name"]
        verify(path, item["sha256"])
        pairs = []
        for row in gpt.rows_from(path):
            a, b, rating = (gpt.integer(row.get(x)) for x in "ABC")
            if a not in domains[story][0] or b not in domains[story][0] or a >= b or rating is None or not 5 <= rating <= 10:
                raise ValueError("Invalid GPT row")
            pairs.append((a, b))
        if len(pairs) != len(set(pairs)):
            raise ValueError("Duplicate GPT row")
        gt[story].append(set(pairs))
    for item in human_manifest:
        story = item["name"].split("_")[1]
        if story not in domains:
            raise ValueError("Unexpected reference file")
        local, global_ids = domains[story]
        rows = human.extract(ROOT / "human-reference-private" / item["name"], item["sha256"])
        pairs, bad = [], False
        for row in rows:
            ar, br = row.get("A"), row.get("B")
            if (ar is None or not str(ar).strip()) and (br is None or not str(br).strip()):
                continue
            a, b = gpt.integer(ar), gpt.integer(br)
            if a is None or b is None or a not in local or b not in local or a == b:
                bad = True
                continue
            pairs.append((a, b))
        if bad:
            excluded[story]["invalid_or_unparsed"] += 1
        elif not pairs:
            excluded[story]["empty"] += 1
        elif all(a in global_ids and b in global_ids for a, b in pairs):
            excluded[story]["ambiguous_numbering"] += 1
        else:
            duplicates[story] += len(pairs)-len(set(pairs))
            ht[story].append(set(pairs))
    out = {}
    expected = {"4003": 9, "4004": 8, "4014": 7}
    for story, (nodes, _) in domains.items():
        hs, gs = ht[story], gt[story]
        if len(gs) != 5 or len(hs) < 2 or len(hs) + sum(excluded[story].values()) != expected[story]:
            raise ValueError("Insufficient or unmatched files")
        out[story] = {"human_expected_files": expected[story], "human_usable_files": len(hs),
                      "human_excluded_files": dict(excluded[story]), "duplicates_collapsed": duplicates[story],
                      "gpt_files": len(gs), "human_mean_list_size": mean(map(len, hs)),
                      "gpt_mean_list_size": mean(map(len, gs)),
                      "gpt_human": summaries(product(gs, hs), nodes),
                      "human_human": summaries(combinations(hs, 2), nodes),
                      "gpt_gpt": summaries(combinations(gs, 2), nodes)}
    result = {"protocol_sha256": PROTOCOL, "gpt_manifest_sha256": GPT_MANIFEST,
              "human_manifest_sha256": human.MANIFEST, "paths": out,
              "equal_path_mean_directed_jaccard": {kind: mean(out[s][kind]["directed_jaccard"]["mean"] for s in out)
                                                   for kind in ("gpt_human", "human_human", "gpt_gpt")},
              "limits": ["File comparisons and related paths are dependent; no human ceiling or population inference.",
                         "Unlisted means not selected, not necessarily a reviewed negative.",
                         "Prior model calls, unique raters, completion, numbering and exact original analysis are not authenticated.",
                         "No CWR score or new model judgment is included."]}
    encoded = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(encoded)
    print("sha256", sha256(encoded).hexdigest())
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
