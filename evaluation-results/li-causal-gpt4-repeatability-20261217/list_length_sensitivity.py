"""Post-hoc overlap sensitivities on the fixed saved-list comparison."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean

import compare_saved_lists as original
import event_schema_audit as schema
import gpt_comparator_audit as gpt
import human_schema_audit as human

ROOT = Path(__file__).parent


def score(a, b):
    if not a or not b:
        raise ValueError("Empty selected list")
    intersection = len(a & b)
    j = intersection / len(a | b)
    max_j = min(len(a), len(b)) / max(len(a), len(b))
    first = intersection / len(a)
    second = intersection / len(b)
    return first, second, intersection / min(len(a), len(b)), intersection / max(len(a), len(b)), j / max_j


def summarize(pairs, symmetric=False):
    pairs = list(pairs)
    values = [score(a, b) for a, b in pairs]
    result = {"comparisons": len(values),
              "shorter_list_overlap_mean": mean(x[2] for x in values),
              "longer_list_coverage_mean": mean(x[3] for x in values),
              "size_ceiling_normalized_jaccard_mean": mean(x[4] for x in values),
              "mean_shorter_to_longer_size_ratio": mean(min(len(a),len(b)) / max(len(a),len(b)) for a,b in pairs),
              "equal_list_sizes": sum(len(a) == len(b) for a,b in pairs)}
    if not symmetric:
        result.update({"first_selection_overlap_mean": mean(x[0] for x in values),
                       "second_selection_coverage_mean": mean(x[1] for x in values),
                       "first_list_shorter": sum(len(a) < len(b) for a,b in pairs)})
    return result


def main():
    global ROOT
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ROOT = args.inputs
    original.verify(ROOT / "COMPARATOR-PROTOCOL-v1.md", original.PROTOCOL)
    gm = json.loads(original.verify(ROOT / "gpt4-comparator-manifest.json", original.GPT_MANIFEST))["files"]
    hm = json.loads(original.verify(ROOT / "human-reference-manifest.private.json", human.MANIFEST))["files"]
    baseline = json.loads(original.verify(ROOT / "saved-list-comparison-v1.json", "053a51c68d9ec7a55225d699a40e9407f1fa20f41a86e593900aef11cb356130"))
    result = {}
    for story, (name, pin) in schema.PINS.items():
        rows = schema.load_rows(ROOT / name, pin)
        local, global_ids = ({gpt.integer(r[c]) for r in rows} for c in "AB")
        model, humans = [], []
        for item in gm:
            if "stv" + story + "_" not in item["name"]:
                continue
            path = ROOT / "gpt4-comparator" / item["name"]
            original.verify(path, item["sha256"])
            pairs = []
            for row in gpt.rows_from(path):
                a, b, rating = (gpt.integer(row.get(x)) for x in "ABC")
                if a not in local or b not in local or a >= b or rating is None or not 5 <= rating <= 10:
                    raise ValueError("Invalid saved GPT row")
                pairs.append((a, b))
            if len(pairs) != len(set(pairs)) or not pairs:
                raise ValueError("Invalid saved GPT list")
            model.append(set(pairs))
        for item in hm:
            if item["name"].split("_")[1] != story:
                continue
            rows_h = human.extract(ROOT / "human-reference-private" / item["name"], item["sha256"])
            pairs, bad = [], False
            for row in rows_h:
                ar, br = row.get("A"), row.get("B")
                if (ar is None or not str(ar).strip()) and (br is None or not str(br).strip()):
                    continue
                a, b = gpt.integer(ar), gpt.integer(br)
                if a is None or b is None or a not in local or b not in local or a == b:
                    bad = True
                else:
                    pairs.append((a, b))
            if not bad and pairs and not all(a in global_ids and b in global_ids for a, b in pairs):
                humans.append(set(pairs))
        if len(model) != baseline["paths"][story]["gpt_files"] or len(humans) != baseline["paths"][story]["human_usable_files"]:
            raise ValueError("Original inclusion counts changed")
        gh = summarize(product(model, humans))
        hh = summarize(combinations(humans, 2), symmetric=True)
        for kind, sets in (("gpt_human", product(model, humans)), ("human_human", combinations(humans, 2))):
            observed = mean(original.jaccard(a, b) for a, b in sets)
            if abs(observed - baseline["paths"][story][kind]["directed_jaccard"]["mean"]) > 1e-12:
                raise ValueError("Original Jaccard changed")
        result[story] = {"gpt_human": gh, "human_human": hh}
    out = {"baseline_sha256": "053a51c68d9ec7a55225d699a40e9407f1fa20f41a86e593900aef11cb356130",
           "paths": result,
           "limits": ["Post-hoc on exposed human reference; unequal instructions and list lengths remain.",
                      "Unlisted means unselected, not a verified negative; no ground-truth precision or recall.",
                      "Size-ceiling normalization is descriptive and does not correct random overlap or dependence.",
                      "Human-human comparison uses shorter and longer list roles; files and story paths are dependent."]}
    encoded = (json.dumps(out, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as f:
        f.write(encoded)
    print("sha256", sha256(encoded).hexdigest())
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main()
