"""Compare author-published PDS ratings with the existing matched CWR panel.

Reads previously opened reader values and saved predictions locally, emitting
aggregate statistics only. Author rows are matched on ID and available metadata;
the source does not bind exact model-visible story bytes.
"""
from collections import Counter, defaultdict
import argparse
import csv
from fractions import Fraction
import hashlib
import io
from itertools import combinations
import json
from pathlib import Path
import random
import runpy

PINS = {
    "gpt4": ("gpt-4_annotations.csv", "57a9f73f31558a6ac42c9fa471908d01e8125d3d5706c2aedb994200cf529aee", "gpt-4"),
    "gpt35": ("gpt-3.5_annotations.csv", "864241376cd881b8c7dc84dd5fb478a6cc26c1bb285552c48b159f9d7d9b1cae", "gpt-3.5"),
}
FIELDS = ("authenticity_score", "empathy_score", "engagement_score", "emotion_provoking_score", "narrative_complexity_score")


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Source differs: " + path.name)
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visual-root", type=Path, required=True)
    parser.add_argument("--author-source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="Create a new aggregate file; default prints only")
    args = parser.parse_args()
    VIS = args.visual_root.resolve(strict=True)
    ROOT = args.author_source_root.resolve(strict=True)
    PRACTICAL = VIS / "psychdepth-practical-20261208"
    code = PRACTICAL / "domain_reader_association_v1.py"
    read(code, "9ec6574f66aff10106b89eb0b340c55f79478d430c0ead581decfddf9c58b05c")
    api = runpy.run_path(str(code))
    load = api["load"]
    projection = load(PRACTICAL / "reference_projection.py", "ad6178fb9893f33927219c4b25352dd0a72f105d1aced4aa5f364a429240ffec")
    scanner = load(VIS / "psychdepth-cohort-v2-20261203/projector.py", "e0937c90177f0325929fbb6523ff288272ba2739c6a2359460c99edacfb25318")
    ranks = load(PRACTICAL / "reader_association.py", "10882ba95c311f589056bcf480454db286efef11ed89f0373fd0a58d8184d211")
    queue_raw = read(VIS / "psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json", "01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736")
    inv = json.loads(read(PRACTICAL / "verified-predictions/manifest-known-through-061.json", "8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3"))
    refs = projection.project(read(VIS / "psychdepth-inputs-20261203/human_annotations.csv", "7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c"), queue_raw, scanner)
    readers = sorted({r["participant_id"] for r in refs})
    lookup = {(r["study_id"], r["participant_id"]): r for r in refs}
    queue = {r["ordinal"]: r for r in json.loads(queue_raw)["entries"]}
    entries = [r for r in inv["records"] if r["case"] >= 5]
    if len(entries) != 51 or len(readers) != 5:
        raise ValueError("Selected cohort differs")
    selected = {queue[e["case"]]["story_id"]: queue[e["case"]] for e in entries}
    if len(selected) != 51:
        raise ValueError("Ambiguous source story IDs")
    authors = {}
    for name, (filename, pin, annotator) in PINS.items():
        rows = list(csv.DictReader(io.StringIO(read(ROOT / filename, pin).decode("utf-8-sig"), newline="")))
        grouped = defaultdict(list)
        for row in rows:
            if row["story_id"] not in selected:
                continue
            source = selected[row["story_id"]]
            if (row["model_short"] != source["model_short"] or row["strategy"] != source["strategy"]
                    or row["llm_annotator"] != annotator):
                raise ValueError("Author output metadata differs")
            grouped[row["story_id"]].append(row)
        if set(grouped) != set(selected):
            raise ValueError("Author output coverage differs")
        values, profile_by_id = {}, {}
        for sid, rows in grouped.items():
            if len(rows) != 3 or {r["participant_id"] for r in rows} != {"0", "1", "2"}:
                raise ValueError("Author persona inventory differs")
            for row in rows:
                previous = profile_by_id.setdefault(row["participant_id"], row["profile"])
                if not row["profile"] or previous != row["profile"]:
                    raise ValueError("Author persona labels differ")
            scores = [Fraction(row[k]) for row in rows for k in FIELDS]
            if len(scores) != 15 or any(x < 1 or x > 5 for x in scores):
                raise ValueError("Author PDS component out of range")
            values[sid] = sum(scores, Fraction()) / 15
        if len(set(profile_by_id.values())) != 3:
            raise ValueError("Author personas are not distinct")
        authors[name] = values

    groups = defaultdict(list)
    for entry in entries:
        case = entry["case"]
        q = queue[case]
        record_raw = read(PRACTICAL / f"verified-predictions/case-{case:03d}.json", entry["sha256"])
        if len(record_raw) != entry["bytes"]:
            raise ValueError("Prediction size differs")
        record = json.loads(record_raw)
        labels = []
        for reader in readers:
            values = [lookup[q["study_id"], reader][key] for key in projection.QUALITY]
            if any(type(x) is not int for x in values):
                raise ValueError("Incomplete existing reader composite")
            labels.append(Fraction(sum(values), len(values)))
        pred = {"cwr": Fraction(record["cwr"]), "adapted_pds": Fraction(record["pds"]),
                **{name: values[q["story_id"]] for name, values in authors.items()}}
        if not 0 <= pred["cwr"] <= 100 or any(not 1 <= pred[k] <= 5 for k in ("adapted_pds", "gpt4", "gpt35")):
            raise ValueError("Prediction outside scale")
        groups[q["premise_id"]].append({"pred": pred, "readers": labels})
    if len(groups) != 10 or sum(len(v) * (len(v) - 1) // 2 for v in groups.values()) != 110:
        raise ValueError("Within-premise pair geometry differs")

    methods = ("cwr", "adapted_pds", "gpt4", "gpt35")
    credit = {m: [] for m in methods}
    counts = {m: Counter() for m in methods}
    for group in groups.values():
        pairs = list(combinations(group, 2))
        for method in methods:
            reader_credit = []
            for reader in range(5):
                total = Fraction()
                for left, right in pairs:
                    model = left["pred"][method] - right["pred"][method]
                    human = left["readers"][reader] - right["readers"][reader]
                    total += Fraction(1, 2) if not model or not human else int(model * human > 0)
                    counts[method]["reader_ties"] += human == 0
                    counts[method]["model_tie_slots"] += model == 0
                reader_credit.append(total / len(pairs))
            credit[method].append(reader_credit)
    means = {m: sum((sum(group, Fraction()) / 5 for group in credit[m]), Fraction()) / 10 for m in methods}
    if means["cwr"] != Fraction(1637, 3000) or means["adapted_pds"] != Fraction(603, 1000):
        raise ValueError("Existing matched results did not reproduce")
    flattened = [row for group in groups.values() for row in group]
    human_mean = [sum(row["readers"], Fraction()) / 5 for row in flattened]
    scales = {}
    for method in methods:
        values = [row["pred"][method] for row in flattened]
        lo, hi = (Fraction(0), Fraction(100)) if method == "cwr" else (Fraction(1), Fraction(5))
        width = (hi - lo) / 10
        scales[method] = {"count": len(values), "distinct": len(set(values)),
            "exact_floor": sum(x == lo for x in values), "exact_ceiling": sum(x == hi for x in values),
            "near_floor": sum(x <= lo + width for x in values), "near_ceiling": sum(x >= hi - width for x in values),
            "spearman_reader_mean": ranks._spearman(values, human_mean),
            "within_premise_tied_pairs": counts[method]["model_tie_slots"] // 5}
    rng = random.Random(20261214)
    boot = {"gpt4_minus_cwr": [], "gpt35_minus_cwr": []}
    for _ in range(20000):
        gs = [rng.randrange(10) for _ in range(10)]
        rs = [rng.randrange(5) for _ in range(5)]
        for author in ("gpt4", "gpt35"):
            difference = sum(float(credit[author][g][r] - credit["cwr"][g][r]) for g in gs for r in rs) / 50
            boot[author + "_minus_cwr"].append(difference)
    for values in boot.values():
        values.sort()
    result = {"policy": "psychdepth_author_pds_matched_development_v1", "stories": 51, "premises": 10,
        "within_premise_pairs": 110, "reader_pair_slots": 550,
        "author_personas_per_story": 3, "author_dimensions_per_persona": 5,
        "equal_premise_reader_credit_exact": {k: str(v) for k, v in means.items()},
        "equal_premise_reader_credit": {k: float(v) for k, v in means.items()},
        "source_pins": {name: item[1] for name, item in PINS.items()},
        "scales": scales, "paired_bootstrap": {"draws": 20000, "seed": 20261214,
          "method": "resample ten premises and five readers with replacement; same reader draws across premises",
          "percentile_indices_zero_based": [499, 19499],
          "intervals": {key: [v[499], v[19499]] for key, v in boot.items()}},
        "limits": ["Post-hoc previously exposed development panel; reader, premise and story dependencies remain.",
          "Author-published historical GPT-4 and GPT-3.5 outputs are distinct from current Sol/high and have no independently authenticated provider receipts here.",
          "Source rows match story ID, author-model label and strategy, but do not bind exact model-visible text or participant display.",
          "Equal-weight mean of three personas and five dimensions is our analysis choice, not necessarily the authors' reported aggregation.",
          "Bootstrap conditions on selected cases and observed readers; exchangeability is an assumption, and missing cases and historical C1 encoding remain unaddressed."]}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.output:
        with args.output.open("xb") as out:
            out.write(raw)
    print(json.dumps({"sha256": hashlib.sha256(raw).hexdigest(), **result}, sort_keys=True))


if __name__ == "__main__":
    main()
