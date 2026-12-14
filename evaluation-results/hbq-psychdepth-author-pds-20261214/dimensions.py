"""Compare saved PsychDepth judgments against each previously opened reader dimension.

Emits aggregate statistics only; CWR's overall score is a broader construct
than each dimension-specific PDS score. No provider or new target is contacted.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import io
from itertools import combinations
import json
from pathlib import Path
import random

DIMENSIONS = ("authenticity", "empathy", "engagement", "emotion_provoking", "narrative_complexity")
AUTHORS = {
    "gpt4": ("gpt-4_annotations.csv", "57a9f73f31558a6ac42c9fa471908d01e8125d3d5706c2aedb994200cf529aee", "gpt-4"),
    "gpt35": ("gpt-3.5_annotations.csv", "864241376cd881b8c7dc84dd5fb478a6cc26c1bb285552c48b159f9d7d9b1cae", "gpt-3.5"),
}


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Source differs: " + path.name)
    return raw


def csvrows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visual-root", type=Path, required=True)
    parser.add_argument("--author-source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    visual = args.visual_root.resolve(strict=True)
    author_root = args.author_source_root.resolve(strict=True)
    practical = visual / "psychdepth-practical-20261208"
    queue = json.loads(read(visual / "psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json", "01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736"))["entries"]
    inv = json.loads(read(practical / "verified-predictions/manifest-known-through-061.json", "8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3"))["records"]
    entries = [r for r in inv if r["case"] >= 5]
    metadata = {r["ordinal"]: r for r in queue}
    if len(entries) != 51 or len({metadata[e["case"]]["story_id"] for e in entries}) != 51:
        raise ValueError("Selected cohort differs")
    human = defaultdict(dict)
    for row in csvrows(read(visual / "psychdepth-inputs-20261203/human_annotations.csv", "7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c")):
        if row["participant_id"] in human[row["study_id"]]:
            raise ValueError("Duplicate reader row")
        human[row["study_id"]][row["participant_id"]] = row
    authors = {}
    for method, (filename, pin, annotator) in AUTHORS.items():
        table = defaultdict(list)
        for row in csvrows(read(author_root / filename, pin)):
            table[row["story_id"]].append(row)
        authors[method] = table
    groups = defaultdict(list)
    readers = None
    for e in entries:
        q = metadata[e["case"]]
        raw = read(practical / f'verified-predictions/case-{e["case"]:03d}.json', e["sha256"])
        if len(raw) != e["bytes"]:
            raise ValueError("Prediction size differs")
        pred = json.loads(raw)
        h = human[q["study_id"]]
        if len(h) != 5 or any(row["story_id"] != q["story_id"] or row["premise_id"] != q["premise_id"] for row in h.values()):
            raise ValueError("Reader identity differs")
        if readers is None:
            readers = sorted(h)
        if sorted(h) != readers:
            raise ValueError("Reader panel differs")
        values = {"cwr": {d: Fraction(pred["cwr"]) for d in DIMENSIONS},
                  "adapted_pds": {d: Fraction(pred["pds_components"][d]) for d in DIMENSIONS}}
        for method, (_, _, annotator) in AUTHORS.items():
            rows = authors[method][q["story_id"]]
            if len(rows) != 3 or {r["participant_id"] for r in rows} != {"0", "1", "2"}:
                raise ValueError("Historical author persona inventory differs")
            if any(r["model_short"] != q["model_short"] or r["strategy"] != q["strategy"] or r["llm_annotator"] != annotator for r in rows):
                raise ValueError("Historical author metadata differs")
            values[method] = {d: sum((Fraction(r[d + "_score"]) for r in rows), Fraction()) / 3 for d in DIMENSIONS}
        if any(not 1 <= values[m][d] <= 5 for m in ("adapted_pds", "gpt4", "gpt35") for d in DIMENSIONS):
            raise ValueError("Dimension score outside scale")
        ref = {reader: {d: Fraction(int(h[reader][d + "_score"])) for d in DIMENSIONS} for reader in readers}
        if any(not 1 <= ref[r][d] <= 5 for r in readers for d in DIMENSIONS):
            raise ValueError("Reader score outside scale")
        groups[q["premise_id"]].append((values, ref))
    if len(groups) != 10 or sum(len(v) * (len(v)-1)//2 for v in groups.values()) != 110:
        raise ValueError("Pair geometry differs")
    methods = ("cwr", "adapted_pds", "gpt4", "gpt35")
    grids = {d: {m: [] for m in methods} for d in DIMENSIONS}
    model_ties = {d: Counter() for d in DIMENSIONS}
    human_ties = Counter()
    for rows in groups.values():
        pairs = list(combinations(rows, 2))
        for d in DIMENSIONS:
            for method in methods:
                group_credits = []
                for reader in readers:
                    credit = Fraction()
                    for (a, ah), (b, bh) in pairs:
                        model = a[method][d] - b[method][d]
                        truth = ah[reader][d] - bh[reader][d]
                        credit += Fraction(1, 2) if not model or not truth else int(model * truth > 0)
                        model_ties[d][method] += model == 0
                        if method == "cwr":
                            human_ties[d] += truth == 0
                    group_credits.append(credit / len(pairs))
                grids[d][method].append(group_credits)
    rng = random.Random(20261214)
    bootstrap = {d: {m: [] for m in methods if m != "cwr"} for d in DIMENSIONS}
    differences = {d: {m: [[float(grids[d][m][g][r] - grids[d]["cwr"][g][r]) for r in range(5)]
                                  for g in range(10)] for m in methods if m != "cwr"} for d in DIMENSIONS}
    for _ in range(20000):
        gs = [rng.randrange(10) for _ in range(10)]
        rs = [rng.randrange(5) for _ in range(5)]
        for d in DIMENSIONS:
            for method in differences[d]:
                grid = differences[d][method]
                bootstrap[d][method].append(sum(grid[g][r] for g in gs for r in rs) / 50)
    output = {}
    for d in DIMENSIONS:
        credits = {m: sum((sum(g, Fraction()) / 5 for g in grids[d][m]), Fraction()) / 10 for m in methods}
        intervals = {}
        for m in bootstrap[d]:
            bootstrap[d][m].sort()
            intervals[m + "_minus_cwr"] = [bootstrap[d][m][499], bootstrap[d][m][19499]]
        output[d] = {"credit_exact": {m: str(x) for m, x in credits.items()},
            "credit": {m: float(x) for m, x in credits.items()},
            "model_ties_among_110_pairs": {m: model_ties[d][m] // 5 for m in methods},
            "reader_ties_among_550_slots": human_ties[d], "paired_bootstrap_intervals": intervals}
    result = {"policy": "psychdepth_author_pds_dimension_diagnostic_v1", "stories": 51, "premises": 10,
              "readers": 5, "within_premise_pairs": 110, "reader_pair_slots_per_dimension": 550,
              "dimensions": output, "bootstrap_draws": 20000, "seed": 20261214,
              "bootstrap_method": "resample premises and readers with replacement, sharing draws across methods and dimensions",
              "limitations": ["Post-hoc multiple comparisons on the previously exposed nonrandom development panel.",
                "CWR overall score and individual PDS dimensions address different constructs.",
                "Historical GPT evaluators differ in model, prompt, three-persona budget and potentially text presentation from Sol.",
                "Conditional bootstrap assumes exchangeability, and does not address missing cases, source encoding, or population uncertainty."]}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.output:
        with args.output.open("xb") as f:
            f.write(raw)
    print(json.dumps({"sha256": hashlib.sha256(raw).hexdigest(), **result}, sort_keys=True))


if __name__ == "__main__":
    main()
