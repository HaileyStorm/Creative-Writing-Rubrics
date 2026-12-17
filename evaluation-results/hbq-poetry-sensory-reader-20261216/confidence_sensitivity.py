"""Compare saved confidence projection with reader means; emit aggregates only."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
LIVE = Path(r"C:\Users\Haile\.codex\visualizations\2026\11\03\01a1a2a6-4320-7242-9fdc-0646e9ff6e1a\poetry-sensory-reader-20261216\live-v1")
PRED = "939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69"
REF = "ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45"

def read(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Source hash differs: " + path.name)
    return raw

def sign(a, b):
    return (a > b) - (a < b)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study-dir", type=Path, required=True)
    parser.add_argument("--live-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pred = json.loads(read(args.study_dir / "predictions-v1.private.json", PRED))
    ref = json.loads(read(args.study_dir / "reader-means-v1.private.json", REF))
    if pred["original_state"] != "completed" or pred["replayed_native_receipts"] != 81 or ref["predictions_sha256"] != PRED:
        raise ValueError("Unexpected source binding")
    rows = []
    for p, r in zip(pred["rows"], ref["case_means"], strict=True):
        if p["case_id"] != r["case_id"] or p["story_sha256"] != r["story_sha256"]:
            raise ValueError("Case mismatch")
        case = args.live_dir / p["case_id"] / "cwr"
        admission = json.loads(read(case.parent / "cwr.admitted.json", p["cwr"]["admission_sha256"]))
        if admission["case"] != p["ordinal"] or admission["arm"] != "cwr" or admission["seal"]["score_sha256"] != p["cwr"]["score_sha256"]:
            raise ValueError("Admission binding differs")
        score = json.loads(read(case / "score.json", p["cwr"]["score_sha256"]))
        verdicts = [json.loads(line) for line in read(case / "verdicts.jsonl", admission["seal"]["verdicts_sha256"]).splitlines() if line.strip()]
        if len(score["domains"]) != 1 or len(verdicts) != 6 or score["status"] != "SCORED":
            raise ValueError("Unexpected scoring")
        questions = {q["question_id"]: q for q in score["domains"][0]["questions"]}
        if set(questions) != set(p["cwr"]["states"]):
            raise ValueError("Leaf bank differs")
        num = den = Fraction()
        for verdict in verdicts:
            q = questions[verdict["question_id"]]
            state = verdict["verdict"]
            if state != q["verdict"] or state != p["cwr"]["states"][verdict["question_id"]] or q["confidence"] != verdict["confidence"]:
                raise ValueError("Verdict differs")
            if state in ("NOT_APPLICABLE", "CANNOT_ASSESS"):
                continue
            c, w = Fraction(str(q["confidence"])), Fraction(str(q["weight"]))
            if state not in ("YES", "NO") or not 0 <= c <= 1 or w <= 0:
                raise ValueError("Unexpected verdict")
            num += w * (c if state == "YES" else 1-c)
            den += w
        mean = r["panels"]["all_behavioral"]["mean_exact"]
        if not den or mean is None or p["direct"]["score"] is None:
            raise ValueError("Incomplete common support")
        rows.append({"confidence": num/den, "canonical": Fraction(str(p["cwr"]["score"])),
                     "direct": Fraction(str(p["direct"]["score"])), "words": Fraction(p["words"]),
                     "reader": Fraction(mean)})
    counts = {k: Counter() for k in ("canonical", "confidence", "direct", "words")}
    tied = 0
    for a,b in combinations(rows, 2):
        truth = sign(a["reader"], b["reader"])
        if not truth:
            tied += 1
            continue
        for key, counter in counts.items():
            direction = sign(a[key], b[key])
            counter["tie" if not direction else "agree" if direction == truth else "oppose"] += 1
    rng = Random(20261217)
    draws = {k: [] for k in ("canonical", "direct", "words")}
    for _ in range(4000):
        mult = Counter(rng.randrange(len(rows)) for _ in rows)
        total = 0
        differences = {k: 0 for k in draws}
        for i,j in combinations(range(len(rows)), 2):
            weight = mult[i]*mult[j]
            truth = sign(rows[i]["reader"], rows[j]["reader"])
            if not weight or not truth:
                continue
            total += weight
            for key in differences:
                differences[key] += weight*truth*(sign(rows[i]["confidence"],rows[j]["confidence"]) - sign(rows[i][key],rows[j][key]))
        if total:
            for key in draws: draws[key].append(Fraction(differences[key], 2*total))
    intervals = {}
    for key, values in draws.items():
        values.sort()
        intervals[key] = [float(values[int((len(values)-1)*p)]) for p in (.025, .975)] if values else None
    result = {"policy": "poetry_imagery_confidence_sensitivity_v2", "prediction_sha256": PRED,
              "reference_sha256": REF, "analyzer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "cases": len(rows), "reader_mean_ties": tied,
              "methods": {key: {**{k: c[k] for k in ("agree", "tie", "oppose")},
                                  "credit": float(Fraction(2*c['agree']+c['tie'], 2*sum(c.values()))) if sum(c.values()) else None}
                          for key,c in counts.items()},
              "distinct_confidence_values": len({r["confidence"] for r in rows}),
              "poem_bootstrap": {"seed": 20261217, "replicates": 4000, "valid": len(draws["direct"]),
                                 "confidence_minus_percentile_95": intervals,
                                 "scope": "Resamples poems jointly, conditional on observed reader means; readers are not resampled."},
              "limits": ["Post-hoc same-source development, not independent confirmation.",
                         "Self-reported confidence is not a calibrated probability or an admitted replacement score.",
                         "Pairs share poems and readers; bootstrap does not account for reader uncertainty."]}
    raw = (json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    with args.output.open("xb") as f: f.write(raw)
    print("sha256", sha256(raw).hexdigest())
    print(json.dumps(result["methods"], sort_keys=True))
    print("distinct confidence projections", result["distinct_confidence_values"], "reader ties", tied)
    print("conditional poem-bootstrap confidence minus", intervals)

if __name__ == "__main__":
    main()
