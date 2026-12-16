"""Recount already opened expert playability comparisons by source design group."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path
import random
from zipfile import ZipFile


PINS = {
    "ludicmetrics_dataset_v1.1.0.zip": "8a6eb34c0b27d892257e9fb3003c770d342c44deeefa6b1f16faac92fe8829e0",
    "predictions-freeze-v1.json": "365862f2e43124bb6c22cda39cc7e0a271f29017e69ca07f6d74fe84291f5c3f",
    "reference-projection-v1.json": "b1cb0785617f1b42692f616f4c60f4a6932751b7f75557e13b5a5b487595cf82",
    "aggregate-v1.json": "d4b0c6b776498f0d12c97f03afc10b7947753469eb404a5f2b7a19991947848d",
}
METHODS = ("canonical", "confidence", "direct", "lpi", "word_count")
GROUPS = ("generator", "cell_id", "gating_arm")
SEED, DRAWS = 20261216, 5000


def pinned(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[path.name]:
        raise ValueError(f"Input hash differs: {path.name}")
    return raw


def discard_number(_):
    return None


def bad_constant(_):
    raise ValueError("Non-finite source metadata")


def index(rows):
    result = {row["item_id"]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate item IDs")
    return result


def load(root):
    prediction = json.loads(pinned(root / "predictions-freeze-v1.json"))
    reference = json.loads(pinned(root / "reference-projection-v1.json"))
    previous = json.loads(pinned(root / "aggregate-v1.json"))
    if (reference["freeze_sha256"] != PINS["predictions-freeze-v1.json"]
            or previous["freeze_sha256"] != reference["freeze_sha256"]
            or previous["reference_sha256"] != PINS["reference-projection-v1.json"]
            or previous["plan_sha256"] != prediction["plan_sha256"]):
        raise ValueError("Prediction, reference or published aggregate binding differs")
    with ZipFile(BytesIO(pinned(root / "ludicmetrics_dataset_v1.1.0.zip"))) as archive:
        names = [name for name in archive.namelist() if name.endswith("/data/backstories_human_rated.jsonl")]
        if len(names) != 1:
            raise ValueError("Unexpected story-member count")
        # No numeric source tokens are interpreted and no human rating member is opened.
        metadata = index([
            {key: row[key] for key in ("item_id", *GROUPS)}
            for line in archive.read(names[0]).splitlines() if line.strip()
            for row in [json.loads(line, parse_int=discard_number, parse_float=discard_number,
                                   parse_constant=bad_constant)]
        ])
    scores, refs = index(prediction["cases"]), index(reference["cases"])
    if len(metadata) != 120 or len(scores) != 36 or scores.keys() != refs.keys() or not scores.keys() <= metadata.keys():
        raise ValueError("Source, prediction or reference membership differs")
    rows = []
    for item, score in scores.items():
        ref = refs[item]
        if ref["reference_state"] != "eligible":
            continue
        values = (ref["overall_mean_fraction"], score["canonical"], score["confidence_fraction"],
                  score["direct"], ref["author_lpi"], score["word_count"])
        if any(value is None for value in values):
            continue
        labels = tuple(metadata[item][key] for key in GROUPS)
        if any(not isinstance(value, str) or not value for value in labels):
            raise ValueError("Missing source design metadata")
        rows.append((labels, tuple(Fraction(str(value)) for value in values)))
    if len(rows) != previous["matched_cases"]:
        raise ValueError("Matched case count differs from original aggregate")
    return rows, previous


def direction(a, b):
    return (a > b) - (a < b)


def summarize(pairs):
    ties = sum(outcomes is None for _, _, outcomes in pairs)
    strict = len(pairs) - ties
    methods = {}
    for k, name in enumerate(METHODS):
        counts = Counter(outcomes[k] for _, _, outcomes in pairs if outcomes is not None)
        methods[name] = {"correct": counts[2], "tie": counts[1], "wrong": counts[0],
                         "credit": float(Fraction(2 * counts[2] + counts[1], 2 * strict)) if strict else None}
    return {"pairs": len(pairs), "reference_ties": ties, "strict_pairs": strict, "methods": methods}


def percentile(values, p):
    values = sorted(values)
    position = (len(values) - 1) * p
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    return values[lower] + (values[upper] - values[lower]) * (position - lower)


def contrast_bootstrap(generators, within, cross):
    rng = random.Random(SEED)
    partitions = {"same_generator": within, "different_generator": cross}
    comparisons = {name: [(i, j, values[1] - values[0]) for i, j, values in pairs if values is not None]
                   for name, pairs in partitions.items()}
    output = {name: [] for name in partitions}
    for _ in range(DRAWS):
        weight = Counter(i for members in generators.values() for i in rng.choices(members, k=len(members)))
        for name, pairs in comparisons.items():
            numerator = denominator = 0
            for i, j, diff in pairs:
                w = weight[i] * weight[j]
                numerator += w * diff
                denominator += w
            if denominator:
                output[name].append(numerator / (2 * denominator))
    return {"seed": SEED, "draws": DRAWS, "resampling_unit": "story within each observed generator",
            "confidence_minus_canonical_intervals": {
                name: {"valid_draws": len(values), "omitted_no_strict_pairs": DRAWS - len(values),
                       "percentile_95_interval": [percentile(values, 0.025), percentile(values, 0.975)] if values else None}
                for name, values in output.items()}}


def analyze(root):
    rows, previous = load(root)
    all_pairs = []
    generators = defaultdict(list)
    for i, (labels, _) in enumerate(rows):
        generators[labels[0]].append(i)
    for (i, (_, a)), (j, (_, b)) in combinations(enumerate(rows), 2):
        h = direction(a[0], b[0])
        outcomes = tuple(1 + h * direction(x, y) for x, y in zip(a[1:], b[1:])) if h else None
        all_pairs.append((i, j, outcomes))
    pooled = summarize(all_pairs)
    for name, result in pooled["methods"].items():
        if (result | {"reference_ties": pooled["reference_ties"], "strict_pairs": pooled["strict_pairs"]}
                != previous["methods"][name]):
            raise ValueError("Recount differs from original pooled aggregate")
    partitions = {}
    for k, field in enumerate(GROUPS):
        same, different = [], []
        for i, j, outcomes in all_pairs:
            (same if rows[i][0][k] == rows[j][0][k] else different).append((i, j, outcomes))
        partitions[field] = {"same": summarize(same), "different": summarize(different)}
        if field == "generator":
            bootstrap = contrast_bootstrap(generators, same, different)
    generator_details = {}
    for name, members in sorted(generators.items()):
        unique = set(members)
        generator_details[name] = summarize([(i, j, scores) for i, j, scores in all_pairs if i in unique and j in unique]) | {"stories": len(members)}
    return {"policy": "ludic_posthoc_design_group_analysis_v1", "input_sha256": PINS,
            "planned_cases": previous["planned_cases"], "matched_cases": len(rows),
            "pooled_reproduces_original": True, "pooled": pooled, "partitions": partitions,
            "within_each_generator": generator_details, "conditional_bootstrap": bootstrap,
            "limits": ["Retrospective analysis of previously exposed expert means and model predictions",
                       "Pairs share stories; experts may rate multiple stories and are not resampled",
                       "Bootstrap intervals condition on the selected generator groups and fixed expert means",
                       "One setting; small groups; no causal, independent confirmation or general quality claim"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="Create this file; otherwise write aggregate JSON to stdout")
    args = parser.parse_args()
    result = json.dumps(analyze(args.study_root), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        with args.output.open("xb") as stream:
            stream.write(result.encode("utf-8"))
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
