"""Count outcome directions after freezing all original model predictions."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIS = Path(r"C:\Users\Haile\.codex\visualizations\2026\11\03\01a1a2a6-4320-7242-9fdc-0646e9ff6e1a")
PLAN = VIS / HERE.name / "prepared-v1/plan.json"
METHODS = ("cwr", "direct", "sensory", "words")
OUTCOMES = ("win", "tie", "reversal", "unavailable")
SHORTER = "more_specific_shorter"


def digest(raw):
    return sha256(raw).hexdigest()


def load(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError("Changed input: " + path.name)
    return json.loads(raw)


def values(row):
    canonical = row["cwr"]["canonical"]
    if row["cwr"]["status"] != "SCORED":
        canonical = None
    return {"cwr": None if canonical is None else Fraction(str(canonical)),
            "direct": row["direct"]["score"], "sensory": row["sensory"]["score"],
            "words": row["words"]}


def compare(a, b):
    return "unavailable" if a is None or b is None else "win" if a > b else "tie" if a == b else "reversal"


def summarize(pairs):
    result = {}
    for arm in METHODS:
        counts = Counter(pair[arm] for pair in pairs)
        result[arm] = {k: counts[k] for k in OUTCOMES} | {
            "planned_pairs": len(pairs), "assessed_pairs": len(pairs) - counts["unavailable"],
        }
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan-sha256", required=True)
    p.add_argument("--predictions-sha256", required=True)
    p.add_argument("--output", type=Path, default=HERE / "aggregate-v1.json")
    args = p.parse_args()
    plan = load(PLAN, args.plan_sha256)
    freeze = load(HERE / "predictions-v1.private.json", args.predictions_sha256)
    if (freeze.get("policy") != "synthetic_poetry_sensory_anchor_predictions_v1"
            or freeze.get("plan_sha256") != args.plan_sha256
            or freeze.get("replayed_native_receipts") != 36 or freeze.get("author_map_opened_by_freezer") is not False
            or len(freeze.get("rows", [])) != 12):
        raise ValueError("A complete replayed prediction freeze is required before unblinding")
    read_rows = {row["case_id"]: row for row in freeze["rows"]}
    expected = {row["case_id"]: (row["ordinal"], row["story_sha256"]) for row in plan["cases"]}
    if len(expected) != 12 or expected != {k: (r["ordinal"], r["story_sha256"]) for k, r in read_rows.items()}:
        raise ValueError("Prediction membership differs from the frozen plan")
    mapping = load(HERE / "author-map.private.json", plan["author_map_sha256"])["pairs"]
    blind = load(HERE / "blind-pairs.json", plan["blind_pairs_sha256"])["pairs"]
    review = load(HERE / "blind-review.private.json", plan["blind_review_sha256"])
    ids = [item[key] for item in mapping for key in ("more_specific", "less_specific")]
    if len(mapping) != 6 or len(ids) != 12 or len(set(ids)) != 12 or set(ids) != set(read_rows):
        raise ValueError("Author pair membership differs")
    if sorted(sorted(pair) for pair in blind) != sorted(sorted(ids[i:i+2]) for i in range(0, 12, 2)):
        raise ValueError("Author pairs differ from the reviewed pairs")
    pairs = []
    for item in mapping:
        a, b = (values(read_rows[item[k]]) for k in ("more_specific", "less_specific"))
        outcome = {method: compare(a[method], b[method]) for method in METHODS}
        outcome["word_count_relation"] = SHORTER if a["words"] < b["words"] else (
            "more_specific_longer" if a["words"] > b["words"] else "equal")
        pairs.append(outcome)
    all_pairs = summarize(pairs)
    shorter = summarize([pair for pair in pairs if pair["word_count_relation"] == SHORTER])
    candidate = all_pairs["sensory"]
    screen = {
        "at_least_four_intended_orderings": candidate["win"] >= 4,
        "at_most_one_reversal": candidate["reversal"] <= 1,
        "at_least_one_more_win_than_each_model_comparator": all(
            candidate["win"] >= all_pairs[arm]["win"] + 1 for arm in ("cwr", "direct")),
        "at_least_two_intended_orderings_when_more_specific_is_shorter": shorter["sensory"]["win"] >= 2,
    }
    # Missing predictions stay unavailable. They cannot establish the candidate's
    # lead over a comparator or that the reversal cap holds on the full six pairs.
    full_comparison = all(all_pairs[arm]["unavailable"] == 0 for arm in ("cwr", "direct", "sensory"))
    patterns = Counter(tuple(pair[arm] for arm in METHODS) + (pair["word_count_relation"],) for pair in pairs)
    state_counts = {}
    for row in read_rows.values():
        for question, state in row["cwr"]["states"].items():
            state_counts.setdefault(question, Counter())[state] += 1
    result = {
        "policy": "synthetic_poetry_sensory_anchor_aggregate_v1", "plan_sha256": args.plan_sha256,
        "predictions_sha256": args.predictions_sha256, "analyzer_sha256": digest(Path(__file__).read_bytes()),
        "all_pairs": all_pairs, "shorter_more_specific_pairs": shorter,
        "blind_agent_agreements": len(set(review["more_specific_ids"]) & {i["more_specific"] for i in mapping}),
        "blind_agent_ambiguous_pairs": review["ambiguous_pairs"],
        "cwr_assessment_state_counts": state_counts,
        "joint_outcome_counts": [
            (dict(zip(METHODS, pattern[:-1], strict=True)) |
             {"word_count_relation": pattern[-1], "pairs": count})
            for pattern, count in sorted(patterns.items())
        ],
        "screen": {"criteria": screen, "complete_model_pair_comparison": full_comparison,
                   "status": "pass" if full_comparison and all(screen.values()) else (
                       "fail" if full_comparison else "inconclusive_missing_pairs")},
        "limitations": [
            "Six synthetic author-directed comparisons, one requested model and no human reference.",
            "Form, meaning, wording and length can change with sensory details; scope is not aesthetic quality.",
            "Agent direction review is not human evidence. The screen cannot establish generalization or promotion.",
        ],
    }
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as output:
        output.write(raw)
    print(json.dumps({"aggregate_sha256": digest(raw), "screen": result["screen"]["status"]}))


if __name__ == "__main__":
    main()
