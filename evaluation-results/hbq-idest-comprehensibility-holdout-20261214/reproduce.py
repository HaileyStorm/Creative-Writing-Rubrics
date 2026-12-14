"""Project the pinned IDEST aggregate, or reproduce the published score table."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


SOURCE_SHA = "accf6b7ee8c619267b3033f8eef53a714f0888f5ef13f0bd835d950ede55e2e9"
LANGUAGES = ("Finnish", "French", "German", "Portuguese", "Spanish", "Turkish")
METHODS = ("canonical", "confidence_projection", "direct", "inverse_words")
STATES = ("match", "tie", "opposite")
COUNTS = (
    "planned_cases", "planned_pairs", "completed_cases", "common_predictions",
    "cases_with_reference", "pairs_missing_prediction", "pairs_missing_reference_only",
    "reference_ties", "strict_reference_pairs",
)
CONTRASTS = ("candidate_minus_canonical", "candidate_minus_direct")


def pair_count(n):
    return n * (n - 1) // 2


def summarize(languages):
    credits = {method: [] for method in METHODS}
    pooled = {method: dict.fromkeys(STATES, 0) for method in METHODS}
    for name in LANGUAGES:
        group = languages[name]
        planned, complete, common, labeled = (
            group[k] for k in ("planned_cases", "completed_cases",
                               "common_predictions", "cases_with_reference")
        )
        pairs = group["strict_reference_pairs"]
        if not (0 <= labeled <= common <= complete <= planned == 12
                and group["planned_pairs"] == pair_count(planned)
                and group["pairs_missing_prediction"] == pair_count(planned) - pair_count(common)
                and group["pairs_missing_reference_only"] == pair_count(common) - pair_count(labeled)
                and 0 < pairs <= pair_count(labeled)
                and group["reference_ties"] == pair_count(labeled) - pairs):
            raise ValueError(f"Inconsistent case or pair counts: {name}")
        for method in METHODS:
            counts = group["methods"][method]
            if (any(type(counts[state]) is not int or counts[state] < 0 for state in STATES)
                    or sum(counts[state] for state in STATES) != pairs):
                raise ValueError(f"Inconsistent comparison counts: {name}, {method}")
            value = Fraction(2 * counts["match"] + counts["tie"], 2 * pairs)
            if counts["credit"] != float(value):
                raise ValueError(f"Inconsistent language credit: {name}, {method}")
            credits[method].append(value)
            for state in STATES:
                pooled[method][state] += counts[state]
    means = {m: sum(values) / len(LANGUAGES) for m, values in credits.items()}
    delta = means["confidence_projection"] - means["canonical"]
    versus_direct = means["confidence_projection"] - means["direct"]
    enough = all(languages[g]["cases_with_reference"] >= 10 for g in LANGUAGES)
    return {
        "equal_language_credit": {m: float(v) for m, v in means.items()},
        "equal_language_credit_exact": {m: str(v) for m, v in means.items()},
        "candidate_minus_canonical": float(delta),
        "candidate_minus_direct": float(versus_direct),
        "pooled_pair_counts": pooled,
        "practical_screen_met": enough and delta >= Fraction(5, 100)
                                and versus_direct >= Fraction(-3, 100),
    }


def project(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("Source aggregate does not match the pinned SHA-256")
    source = json.loads(raw)
    languages = {}
    for name in LANGUAGES:
        row = source["per_language"][name]
        languages[name] = {
            **{key: row[key] for key in COUNTS},
            "methods": {m: {k: row["methods"][m][k] for k in ("credit", *STATES)}
                        for m in METHODS},
        }
    summary = summarize(languages)
    if any(summary[k] != source[k] for k in summary):
        raise ValueError("Recomputed summary differs from source")
    bootstrap = source["bootstrap"]
    states = source["case_states"]
    return {
        "policy": "idest_holdout_combined_public_aggregate_v1",
        "source_aggregate_sha256": SOURCE_SHA,
        "original_join_established": source["original_join_established"],
        "case_states": {key: states[key] for key in ("completed", "held")},
        **{key: source[key] for key in ("planned_cases", "planned_within_language_pairs",
                                      "common_predictions", "common_cases_with_reference")},
        **summary,
        "strict_reference_pairs": sum(row["strict_reference_pairs"] for row in languages.values()),
        "reference_ties": sum(row["reference_ties"] for row in languages.values()),
        "pairs_missing_prediction": sum(row["pairs_missing_prediction"] for row in languages.values()),
        "pairs_missing_reference_only": sum(row["pairs_missing_reference_only"] for row in languages.values()),
        "per_language": languages,
        "score_occupancy": {m: {k: source["score_occupancy"][m][k]
                                for k in ("count", "near_floor", "near_ceiling")}
                            for m in METHODS[:-1]},
        "bootstrap": {
            **{key: bootstrap[key] for key in ("seed", "draws_planned", "draws_usable")},
            "equal_language_credit_intervals": {
                m: bootstrap["equal_language_credit_intervals"][m] for m in METHODS
            },
            "paired_difference_intervals": {
                key: bootstrap["paired_difference_intervals"][key] for key in CONTRASTS
            },
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, metavar="PINNED_SOURCE_AGGREGATE")
    args = parser.parse_args()
    if args.project is not None:
        result = project(args.project)
    else:
        published = json.loads(Path(__file__).with_name("aggregate.json").read_bytes())
        result = summarize(published["per_language"])
        if any(result[k] != published[k] for k in result):
            raise ValueError("Published summary differs from published counts")
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
