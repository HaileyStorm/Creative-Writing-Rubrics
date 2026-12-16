"""Describe order effects and prompt-group sensitivity on saved Sigma judgments."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
PREDICTION_SHA = "9157f68bcbd3b0852e754b97c6878c26854a0a15aca6240e7230d32036805097"
BASELINE_SHA = "bfdc9cafbb849746509019f49296e22b8d5eaac3ba689a7511c4ea98318c955e"
AGGREGATE_SHA = "f9bad4e4d2935eb3a0ec4e6b4fe1b4822161ab46ff5456090b812ddbeb04d6b5"
METHODS = ("pairwise", "cwr", "direct", "words")


def checked(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError("Source changed: " + path.name)
    return data


def direction(a, b):
    return (a > b) - (a < b)


def main():
    global HERE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    HERE = args.study_root.resolve()
    checked(HERE / "baseline.py", BASELINE_SHA)
    old = runpy.run_path(str(HERE / "baseline.py"))
    result = json.loads(checked(HERE / "pairwise-aggregate.json", AGGREGATE_SHA))
    frozen = json.loads(checked(HERE / "predictions.private.json", PREDICTION_SHA))
    plan, initial, saved = (json.loads(old["read"](name)) for name in ("pairs", "original_plan", "freeze"))
    specs = {r["response_id"]: r for r in initial["cases"]}
    previous = {r["response_id"]: r for r in saved["cases"]}
    if (len(specs), len(previous), len(plan["pairs"]), len(frozen["rows"])) != (25, 25, 25, 50):
        raise ValueError("Saved inventory differs")
    if (frozen["policy"] != "sigma_engagement_pairwise_predictions_v1" or frozen["run_status"] != "completed"
            or frozen["native_receipts_replayed"] != 50 or result["predictions_sha256"] != PREDICTION_SHA):
        raise ValueError("Prediction binding differs")
    ratings = {}
    for line in old["read"]("source").splitlines():
        # Full rows decode in memory; interpret ratings only for these 25 previously examined passages.
        item = json.loads(line)
        key = item["response_id"]
        if key not in specs:
            continue
        raw = item["response_text"].encode("utf-8")
        if (key in ratings or item["prompt_id"] != specs[key]["prompt_id"]
                or sha256(raw).hexdigest() != specs[key]["artifact"]["sha256"]):
            raise ValueError("Source input differs")
        values = [Fraction(str(x["engagement"])) for x in item["human_reviews"] if x.get("engagement") is not None]
        if len(values) < 2:
            raise ValueError("Insufficient reader reference")
        ratings[key] = {"mean": sum(values, Fraction()) / len(values), "words": len(raw.decode("utf-8").split())}
    if set(ratings) != set(specs) or set(previous) != set(specs):
        raise ValueError("Selected membership differs")
    responses = {(r["pair"], r["order"]): r["choice"] for r in frozen["rows"]}
    if len(responses) != 50:
        raise ValueError("Paired response identities differ")
    groups, positions, categories = defaultdict(lambda: defaultdict(list)), Counter(), Counter()
    for pair in plan["pairs"]:
        a, b = pair["left_response_id"], pair["right_response_id"]
        if previous[a]["prompt_id"] != previous[b]["prompt_id"] or pair["group"] != previous[a]["prompt_id"]:
            raise ValueError("Prompt identity differs")
        ab, ba = responses[(pair["pair"], "ab")], responses[(pair["pair"], "ba")]
        if ab not in ("A", "B", "TIE") or ba not in ("A", "B", "TIE"):
            raise ValueError("Missing or unassessable order")
        positions[f"ab_{ab}"] += 1
        positions[f"ba_{ba}"] += 1
        one = {"A": 1, "B": -1, "TIE": 0}[ab]
        two = -{"A": 1, "B": -1, "TIE": 0}[ba]
        if one == two and one:
            selected = one
            categories["stable"] += 1
        else:
            selected = 0
            categories["reversal_first" if ab == ba == "A" else "reversal_second" if ab == ba == "B" else "other_tie"] += 1
        cwr_a, cwr_b = previous[a]["cwr"][old["QID"]], previous[b]["cwr"][old["QID"]]
        if cwr_a not in ("YES", "NO") or cwr_b not in ("YES", "NO"):
            raise ValueError("Unassessed CWR leaf")
        predictions = {"pairwise": selected, "cwr": direction(cwr_a == "YES", cwr_b == "YES"),
                       "direct": direction(previous[a]["direct"]["engagement"], previous[b]["direct"]["engagement"]),
                       "words": direction(ratings[a]["words"], ratings[b]["words"])}
        human = direction(ratings[a]["mean"], ratings[b]["mean"])
        for name, pred in predictions.items():
            groups[pair["group"]][name].append(Fraction(1, 2) if not pred or not human else Fraction(int(pred == human)))
    if len(groups) != 5 or any(len(g[m]) != 5 for g in groups.values() for m in METHODS):
        raise ValueError("Prompt or pair coverage differs")
    credits = {name: [sum(group[name], Fraction()) / 5 for group in groups.values()] for name in METHODS}
    for name in METHODS:
        observed = sum(credits[name], Fraction()) / 5
        expected = Fraction(result["mean_reference"]["methods"][name]["equal_prompt_credit_exact"])
        if observed != expected:
            raise ValueError("Published mean credit differs")
    sensitivity = {}
    rng = Random(20261216)
    for other in ("direct", "cwr", "words"):
        delta = [x-y for x, y in zip(credits["pairwise"], credits[other], strict=True)]
        leave_one_out = [(sum(delta, Fraction())-delta[i])/4 for i in range(5)]
        draws = sorted(sum((delta[rng.randrange(5)] for _ in range(5)), Fraction())/5 for _ in range(10000))
        sensitivity[other] = {"difference": float(sum(delta, Fraction())/5),
                              "leave_one_prompt_out_min": float(min(leave_one_out)),
                              "leave_one_prompt_out_max": float(max(leave_one_out)),
                              "prompt_bootstrap_95_percent": [float(draws[249]), float(draws[9749])]}
    output = {"policy": "sigma_engagement_order_sensitivity_v1", "prediction_sha256": PREDICTION_SHA,
              "source_aggregate_sha256": AGGREGATE_SHA, "pairs": 25, "prompt_groups": 5,
              "presentation_choices": dict(positions), "order_categories": dict(categories),
              "pairwise_minus": sensitivity, "bootstrap_draws": 10000, "bootstrap_seed": 20261216,
              "limits": "Post-hoc on five previously exposed prompts; pairs share texts and readers. Prompt resampling does not cover reader, corpus or model variation. Source reviewer identity is not authenticated."}
    raw = (json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"sha256": sha256(raw).hexdigest(), **output}, sort_keys=True))


if __name__ == "__main__":
    main()
