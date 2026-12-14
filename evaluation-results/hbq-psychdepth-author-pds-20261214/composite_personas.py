"""Matched composite agreement for three saved personas and their mean.

This post-hoc analysis reads previously opened reader references and historical
author outputs. It reports aggregate data only, not person-level records.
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

FIELDS = ("authenticity_score", "empathy_score", "engagement_score", "emotion_provoking_score", "narrative_complexity_score")
FILES = {"gpt4": ("gpt-4_annotations.csv", "57a9f73f31558a6ac42c9fa471908d01e8125d3d5706c2aedb994200cf529aee", "gpt-4"),
         "gpt35": ("gpt-3.5_annotations.csv", "864241376cd881b8c7dc84dd5fb478a6cc26c1bb285552c48b159f9d7d9b1cae", "gpt-3.5")}


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Source differs: " + path.name)
    return raw


def table(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visual-root", type=Path, required=True)
    parser.add_argument("--author-source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    visual = args.visual_root.resolve(strict=True)
    root = args.author_source_root.resolve(strict=True)
    queue = json.loads(read(visual / "psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json", "01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736"))["entries"]
    inventory = json.loads(read(visual / "psychdepth-practical-20261208/verified-predictions/manifest-known-through-061.json", "8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3"))["records"]
    entries = [e for e in inventory if e["case"] >= 5]
    mapping = {q["ordinal"]: q for q in queue}
    if len(entries) != 51 or len({mapping[e["case"]]["story_id"] for e in entries}) != 51:
        raise ValueError("Selected sample differs")
    human = defaultdict(dict)
    for row in table(read(visual / "psychdepth-inputs-20261203/human_annotations.csv", "7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c")):
        if row["participant_id"] in human[row["study_id"]]:
            raise ValueError("Duplicate reader")
        human[row["study_id"]][row["participant_id"]] = row
    author = {}
    for method, (name, pin, annotator) in FILES.items():
        author[method] = defaultdict(dict)
        for row in table(read(root / name, pin)):
            if row["participant_id"] in author[method][row["story_id"]]:
                raise ValueError("Duplicate author persona")
            author[method][row["story_id"]][row["participant_id"]] = row
    groups = defaultdict(list)
    readers = None
    profiles = {method: {} for method in FILES}
    for entry in entries:
        q = mapping[entry["case"]]
        h = human[q["study_id"]]
        if len(h) != 5 or any(row["story_id"] != q["story_id"] or row["premise_id"] != q["premise_id"] for row in h.values()):
            raise ValueError("Reader identity differs")
        if readers is None:
            readers = sorted(h)
        if sorted(h) != readers:
            raise ValueError("Reader panel differs")
        ref = {r: sum((Fraction(int(h[r][f])) for f in FIELDS), Fraction()) / 5 for r in readers}
        values = {}
        for method, (_, _, annotator) in FILES.items():
            rows = author[method][q["story_id"]]
            if set(rows) != {"0", "1", "2"}:
                raise ValueError("Persona inventory differs")
            for pid, row in rows.items():
                if row["model_short"] != q["model_short"] or row["strategy"] != q["strategy"] or row["llm_annotator"] != annotator:
                    raise ValueError("Author metadata differs")
                if not row["profile"] or profiles[method].setdefault(pid, row["profile"]) != row["profile"]:
                    raise ValueError("Persona identity differs")
            scores = {pid: sum((Fraction(row[f]) for f in FIELDS), Fraction()) / 5 for pid, row in rows.items()}
            if any(not 1 <= x <= 5 for x in scores.values()):
                raise ValueError("Score outside PDS scale")
            scores["mean"] = sum(scores.values(), Fraction()) / 3
            values[method] = scores
        groups[q["premise_id"]].append((values, ref))
    if len(groups) != 10 or sum(len(v) * (len(v) - 1) // 2 for v in groups.values()) != 110:
        raise ValueError("Pair geometry differs")
    methods = ("0", "1", "2", "mean")
    grids = {model: {m: [] for m in methods} for model in FILES}
    ties = {model: Counter() for model in FILES}
    consensus = {model: Counter() for model in FILES}
    absolute = {model: [] for model in FILES}
    for group in groups.values():
        pairs = list(combinations(group, 2))
        for model in FILES:
            for values, _ in group:
                for a, b in combinations(("0", "1", "2"), 2):
                    absolute[model].append(abs(values[model][a] - values[model][b]))
            for left, right in pairs:
                signs = [(left[0][model][pid] > right[0][model][pid]) - (left[0][model][pid] < right[0][model][pid]) for pid in ("0", "1", "2")]
                key = "strict_opposition" if -1 in signs and 1 in signs else "all_tied" if signs == [0, 0, 0] else "partial_ties" if 0 in signs else "strict_unanimity"
                consensus[model][key] += 1
            for method in methods:
                per_reader = []
                for reader in readers:
                    total = Fraction()
                    for left, right in pairs:
                        d = left[0][model][method] - right[0][model][method]
                        h = left[1][reader] - right[1][reader]
                        total += Fraction(1, 2) if not d or not h else int(d * h > 0)
                        ties[model][method] += d == 0
                    per_reader.append(total / len(pairs))
                grids[model][method].append(per_reader)
    baseline = json.loads(read(root / "aggregate-v1.json", "466ea6ae06c6b359adab1cbb84d07913c2bbb3d6e34af96b77e606995963a122"))
    rng = random.Random(20261214)
    results = {}
    for model in FILES:
        means = {m: sum((sum(g, Fraction()) / 5 for g in grids[model][m]), Fraction()) / 10 for m in methods}
        if str(means["mean"]) != baseline["equal_premise_reader_credit_exact"][model] or ties[model]["mean"] // 5 != baseline["scales"][model]["within_premise_tied_pairs"]:
            raise ValueError("Previously published composite did not reproduce")
        if sum(consensus[model].values()) != 110:
            raise ValueError("Persona pair counts differ")
        delta = [[float(grids[model]["mean"][g][r] - sum(grids[model][str(i)][g][r] for i in range(3)) / 3) for r in range(5)] for g in range(10)]
        draws = []
        for _ in range(20000):
            gs = [rng.randrange(10) for _ in range(10)]
            rs = [rng.randrange(5) for _ in range(5)]
            draws.append(sum(delta[g][r] for g in gs for r in rs) / 50)
        draws.sort()
        singles = [means[str(i)] for i in range(3)]
        average_single = sum(singles, Fraction()) / 3
        results[model] = {"single_persona_credit_range": [float(min(singles)), float(max(singles))],
            "average_single_persona_credit": float(average_single), "three_persona_mean_credit": float(means["mean"]),
            "mean_minus_average_single_exact": str(means["mean"] - average_single),
            "mean_minus_average_single_bootstrap": [draws[499], draws[19499]],
            "single_persona_tied_pair_range": [min(ties[model][str(i)] // 5 for i in range(3)), max(ties[model][str(i)] // 5 for i in range(3))],
            "three_persona_mean_tied_pairs": ties[model]["mean"] // 5,
            "persona_pair_order": dict(consensus[model]),
            "mean_absolute_persona_difference_on_1_to_5_scale": float(sum(absolute[model], Fraction()) / len(absolute[model]))}
    result = {"policy": "psychdepth_author_composite_persona_v1", "stories": 51, "premises": 10,
        "within_premise_pairs": 110, "readers": 5, "reader_pair_slots": 550, "models": results,
        "bootstrap": {"draws": 20000, "seed": 20261214,
            "method": "paired resampling of ten premises and five readers with replacement; same readers across premises",
            "note": "random stream is sequential by model; interval does not resample personas"},
        "limitations": ["Post-hoc previously exposed selected panel; no same-prompt repeated model calls.",
            "Personas are different instructions, not interchangeable repetitions; average-single is a descriptive comparator.",
            "The three-persona mean uses three saved responses versus one; model, prompt, runtime, source display and costs are not controlled against Sol.",
            "Bootstrap conditions on observed cases and personas, assumes premise/reader exchangeability, and excludes missing-case and population uncertainty."]}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.output:
        with args.output.open("xb") as f:
            f.write(raw)
    print(json.dumps({"sha256": hashlib.sha256(raw).hexdigest(), **result}, sort_keys=True))


if __name__ == "__main__":
    main()
