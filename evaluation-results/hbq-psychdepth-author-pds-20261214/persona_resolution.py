"""Compare each author's saved persona score with its three-persona mean.

Uses the existing exposed 51-story reader panel. Prints only aggregate ranges;
the individual persona observations and reader ratings remain private.
"""
from collections import defaultdict
from fractions import Fraction
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from itertools import combinations

DIMS = ("authenticity", "empathy", "engagement", "emotion_provoking", "narrative_complexity")


def pinned(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Input changed")
    return raw


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visual-root", type=Path, required=True)
    parser.add_argument("--author-source-root", type=Path, required=True)
    args = parser.parse_args()
    VIS = args.visual_root.resolve(strict=True)
    ROOT = args.author_source_root.resolve(strict=True)
    queue = json.loads(pinned(VIS / "psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json", "01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736"))["entries"]
    inv = json.loads(pinned(VIS / "psychdepth-practical-20261208/verified-predictions/manifest-known-through-061.json", "8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3"))["records"]
    metadata = {q["ordinal"]: q for q in queue}
    humans = defaultdict(dict)
    for row in rows(pinned(VIS / "psychdepth-inputs-20261203/human_annotations.csv", "7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c")):
        if row["participant_id"] in humans[row["study_id"]]:
            raise ValueError("Duplicate human row")
        humans[row["study_id"]][row["participant_id"]] = row
    files = {"gpt4": ("gpt-4_annotations.csv", "57a9f73f31558a6ac42c9fa471908d01e8125d3d5706c2aedb994200cf529aee"),
             "gpt35": ("gpt-3.5_annotations.csv", "864241376cd881b8c7dc84dd5fb478a6cc26c1bb285552c48b159f9d7d9b1cae")}
    author = {}
    for method, (name, pin) in files.items():
        author[method] = defaultdict(dict)
        for row in rows(pinned(ROOT / name, pin)):
            if row["participant_id"] in author[method][row["story_id"]]:
                raise ValueError("Duplicate persona")
            author[method][row["story_id"]][row["participant_id"]] = row
    grouped = defaultdict(list)
    readers = None
    for entry in inv:
        if entry["case"] < 5:
            continue
        q = metadata[entry["case"]]
        h = humans[q["study_id"]]
        if len(h) != 5 or any(row["story_id"] != q["story_id"] or row["premise_id"] != q["premise_id"] for row in h.values()):
            raise ValueError("Reader identity differs")
        if readers is None:
            readers = sorted(h)
        if sorted(h) != readers:
            raise ValueError("Reader panel differs")
        vals = {}
        for method in files:
            persona = author[method][q["story_id"]]
            if set(persona) != {"0", "1", "2"} or any(row["model_short"] != q["model_short"] or row["strategy"] != q["strategy"] for row in persona.values()):
                raise ValueError("Author metadata differs")
            vals[method] = {d: {pid: Fraction(row[d + "_score"]) for pid, row in persona.items()} for d in DIMS}
        grouped[q["premise_id"]].append((vals, h))
    if len(grouped) != 10 or sum(len(x) for x in grouped.values()) != 51:
        raise ValueError("Panel differs")
    reference = json.loads(pinned(ROOT / "dimensions-v1.json", "992866494519d1935a25f5b7c4c0bdf7f682339336d485dee2ed00ea016c919f"))
    result = {}
    for dim in DIMS:
        result[dim] = {}
        for method in files:
            credits = defaultdict(Fraction)
            ties = defaultdict(int)
            for group in grouped.values():
                pairs = list(combinations(group, 2))
                for (a, ah), (b, bh) in pairs:
                    for pid in ("0", "1", "2", "mean"):
                        delta = (sum(a[method][dim].values(), Fraction()) - sum(b[method][dim].values(), Fraction())) / 3 if pid == "mean" else a[method][dim][pid] - b[method][dim][pid]
                        ties[pid] += delta == 0
                        for reader in readers:
                            truth = int(ah[reader][dim + "_score"]) - int(bh[reader][dim + "_score"])
                            c = Fraction(1, 2) if not delta or not truth else Fraction(int(delta * truth > 0))
                            credits[pid] += c / (len(pairs) * 5 * len(grouped))
            if str(credits["mean"]) != reference["dimensions"][dim]["credit_exact"][method] or ties["mean"] != reference["dimensions"][dim]["model_ties_among_110_pairs"][method]:
                raise ValueError("Averaged result differs from dimension analysis")
            single = [credits[str(i)] for i in range(3)]
            result[dim][method] = {"single_persona_credit_range": [float(min(single)), float(max(single))],
                "mean_single_persona_credit": float(sum(single, Fraction()) / 3), "averaged_score_credit": float(credits["mean"]),
                "single_persona_tie_range": [min(ties[str(i)] for i in range(3)), max(ties[str(i)] for i in range(3))],
                "averaged_score_ties": ties["mean"]}
    print(json.dumps({"policy": "psychdepth_author_persona_resolution_v1", "stories": 51, "pairs": 110,
        "dimensions": result, "limits": ["Post-hoc, previously exposed, selected data; persona identities and cases are not independent samples.",
        "Averaging is applied to the same three retained scores and is not a controlled new evaluator experiment.",
        "Historical model, prompt, source display and budgets are not matched to the current Sol adaptation."]}, sort_keys=True))


if __name__ == "__main__":
    main()
