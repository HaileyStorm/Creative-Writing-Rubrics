"""Decompose the six-leaf confidence projection into tie resolution and calibration."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random


POLICY = "cwr_poetry_confidence_scoring_step_v2"
IDENTITY = ("case_id", "ordinal", "item_id", "type", "block", "story_sha256")
PANELS = (
    {
        "name": "sensory_27",
        "cases": 27,
        "receipts": 81,
        "predictions_sha256": "939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69",
        "references_sha256": "ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45",
        "strict_pairs": 351,
        "reader_ties": 0,
        "canonical_tied": 325,
        "canonical_agree": 25,
        "canonical_oppose": 1,
        "same_verdict_pairs": 192,
        "confidence_agree": 242,
        "confidence_tie": 2,
    },
    {
        "name": "expansion_28",
        "cases": 28,
        "receipts": 56,
        "predictions_sha256": "82380c962d2b3892b949ee8f77f242569016bdce2b34789b23b17b118acf7817",
        "references_sha256": "6314498344bce861a89f67cc3c97ef3f018fbe7d901431cb31775ee150b0d1ba",
        "strict_pairs": 377,
        "reader_ties": 1,
        "canonical_tied": 350,
        "canonical_agree": 18,
        "canonical_oppose": 9,
        "same_verdict_pairs": 180,
        "confidence_agree": 223,
        "confidence_tie": 0,
    },
)
METHODS = (
    "canonical",
    "confidence_projection",
    "canonical_with_confidence_tiebreak",
    "same_verdict_confidence_tiebreak",
    "direct_vividness",
    "word_count",
)


def digest(raw):
    return sha256(raw).hexdigest()


def read_pinned(path, expected, label):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError("Changed source: " + label)
    return raw


def sign(left, right):
    return (left > right) - (left < right)


def direction(method, left, right):
    if method == "canonical":
        return sign(left["canonical"], right["canonical"])
    if method == "confidence_projection":
        return sign(left["confidence"], right["confidence"])
    if method == "canonical_with_confidence_tiebreak":
        canonical_direction = sign(left["canonical"], right["canonical"])
        if canonical_direction:
            return canonical_direction
        return sign(left["confidence"], right["confidence"])
    if method == "same_verdict_confidence_tiebreak":
        canonical_direction = sign(left["canonical"], right["canonical"])
        if canonical_direction:
            return canonical_direction
        if left["pattern"] != right["pattern"]:
            return 0
        return sign(left["confidence"], right["confidence"])
    if method == "direct_vividness":
        return sign(left["direct"], right["direct"])
    if method == "word_count":
        return sign(left["words"], right["words"])
    raise ValueError("Unknown method: " + method)


def pair_summary(pairs, method, rows):
    counts = Counter()
    for i, j, truth in pairs:
        counts[1 + truth * direction(method, rows[i], rows[j])] += 1
    agree, tie, oppose = counts[2], counts[1], counts[0]
    if agree + tie + oppose != len(pairs):
        raise ValueError("Pair accounting differs")
    credit = float(Fraction(2 * agree + tie, 2 * len(pairs))) if pairs else None
    return {"agree": agree, "tie": tie, "oppose": oppose, "ordering_credit": credit}


def load_panel(directory, live_directory, spec):
    prediction_raw = read_pinned(
        directory / "predictions-v1.private.json",
        spec["predictions_sha256"],
        spec["name"] + " predictions",
    )
    reference_raw = read_pinned(
        directory / "reader-means-v1.private.json",
        spec["references_sha256"],
        spec["name"] + " reader means",
    )
    predicted = json.loads(prediction_raw)
    reference = json.loads(reference_raw)
    if (
        predicted.get("original_state") != "completed"
        or predicted.get("planned_cases") != spec["cases"]
        or predicted.get("replayed_native_receipts") != spec["receipts"]
        or predicted.get("reference_values_opened") is not False
        or len(predicted.get("rows", [])) != spec["cases"]
    ):
        raise ValueError("Prediction coverage differs: " + spec["name"])
    if reference.get("predictions_sha256") != spec["predictions_sha256"]:
        raise ValueError("Reference binding differs: " + spec["name"])
    case_means = reference.get("case_means")
    if not isinstance(case_means, list) or len(case_means) != spec["cases"]:
        raise ValueError("Reference coverage differs: " + spec["name"])
    rows = []
    leaves = None
    for produced, observed in zip(predicted["rows"], case_means, strict=True):
        if any(produced.get(key) != observed.get(key) for key in IDENTITY):
            raise ValueError("Case identity differs: " + spec["name"])
        cwr_directory = live_directory / produced["case_id"] / "cwr"
        admission = json.loads(
            read_pinned(
                cwr_directory.parent / "cwr.admitted.json",
                produced["cwr"]["admission_sha256"],
                spec["name"] + " admission",
            )
        )
        if (
            admission.get("case") != produced["ordinal"]
            or admission.get("arm") != "cwr"
            or admission.get("seal", {}).get("score_sha256") != produced["cwr"]["score_sha256"]
        ):
            raise ValueError("Admission binding differs: " + spec["name"])
        score = json.loads(
            read_pinned(
                cwr_directory / "score.json",
                produced["cwr"]["score_sha256"],
                spec["name"] + " score",
            )
        )
        verdicts = [
            json.loads(line)
            for line in read_pinned(
                cwr_directory / "verdicts.jsonl",
                admission["seal"]["verdicts_sha256"],
                spec["name"] + " verdicts",
            ).splitlines()
            if line.strip()
        ]
        if len(score.get("domains", [])) != 1 or len(verdicts) != 6 or score.get("status") != "SCORED":
            raise ValueError("Scoring shape differs: " + spec["name"])
        questions = {q["question_id"]: q for q in score["domains"][0]["questions"]}
        if (
            len(questions) != 6
            or set(questions) != set(produced["cwr"]["states"])
            or {verdict["question_id"] for verdict in verdicts} != set(questions)
        ):
            raise ValueError("Leaf bank differs: " + spec["name"])
        if leaves is None:
            leaves = sorted(questions)
        elif sorted(questions) != leaves:
            raise ValueError("Leaf order differs: " + spec["name"])
        numerator = denominator = Fraction()
        for verdict in verdicts:
            question = questions[verdict["question_id"]]
            state = verdict["verdict"]
            if (
                state != question["verdict"]
                or state != produced["cwr"]["states"][verdict["question_id"]]
                or question["confidence"] != verdict["confidence"]
            ):
                raise ValueError("Verdict differs: " + spec["name"])
            if state in {"NOT_APPLICABLE", "CANNOT_ASSESS"}:
                continue
            confidence = Fraction(str(question["confidence"]))
            weight = Fraction(str(question["weight"]))
            if state not in {"YES", "NO"} or not 0 <= confidence <= 1 or weight <= 0:
                raise ValueError("Confidence or weight invalid: " + spec["name"])
            numerator += weight * (confidence if state == "YES" else 1 - confidence)
            denominator += weight
        if denominator <= 0:
            raise ValueError("Empty confidence denominator: " + spec["name"])
        mean = observed["panels"]["all_behavioral"]["mean_exact"]
        if (
            produced["cwr"].get("score") is None
            or produced["direct"].get("score") is None
            or mean is None
        ):
            raise ValueError("Missing common support: " + spec["name"])
        pattern = tuple(produced["cwr"]["states"][leaf] for leaf in leaves)
        rows.append(
            {
                "canonical": Fraction(str(produced["cwr"]["score"])),
                "confidence": numerator / denominator,
                "direct": Fraction(str(produced["direct"]["score"])),
                "words": Fraction(str(produced["words"])),
                "reader": Fraction(str(mean)),
                "pattern": pattern,
            }
        )
    return rows


def calibration_summary(rows):
    mapped = []
    for row in rows:
        truth = (row["reader"] - 1) / 6
        values = {
            "canonical": row["canonical"] / 100,
            "confidence_projection": row["confidence"],
            "direct_vividness": (row["direct"] - 1) / 6,
            "midpoint": Fraction(1, 2),
        }
        if not 0 <= truth <= 1 or any(not 0 <= value <= 1 for value in values.values()):
            raise ValueError("Mapped score out of range")
        mapped.append({key: value - truth for key, value in values.items()})
    methods = ("canonical", "confidence_projection", "direct_vividness", "midpoint")
    summary = {}
    for method in methods:
        errors = [residuals[method] for residuals in mapped]
        summary[method] = {
            "mae": float(sum(map(abs, errors), Fraction()) / len(errors)),
            "signed_bias": float(sum(errors, Fraction()) / len(errors)),
            "above": sum(error > 0 for error in errors),
            "equal": sum(error == 0 for error in errors),
            "below": sum(error < 0 for error in errors),
        }
    rng = Random(20261217)
    draws = {key: [] for key in ("canonical", "direct_vividness", "midpoint")}
    for _ in range(4000):
        sample = [mapped[rng.randrange(len(mapped))] for _ in mapped]
        for key in draws:
            draws[key].append(
                sum(
                    (abs(errors["confidence_projection"]) - abs(errors[key]) for errors in sample),
                    Fraction(),
                )
                / len(sample)
            )
    intervals = {}
    for key, values in draws.items():
        values.sort()
        intervals[key] = [float(values[int((len(values) - 1) * p)]) for p in (0.025, 0.975)]
    return {
        "mapping": "CWR / 100; confidence unchanged; direct and reader (score - 1) / 6; midpoint = 0.5.",
        "methods": summary,
        "poem_bootstrap": {
            "seed": 20261217,
            "replicates": 4000,
            "valid": len(draws["canonical"]),
            "undefined": 4000 - len(draws["canonical"]),
            "confidence_minus_mae_percentile_95": intervals,
            "scope": "Resamples poems and holds observed reader means fixed; readers are not resampled.",
        },
    }


def analyse_panel(rows, spec):
    strict = []
    reader_ties = 0
    for i, j in combinations(range(len(rows)), 2):
        truth = sign(rows[i]["reader"], rows[j]["reader"])
        if truth:
            strict.append((i, j, truth))
        else:
            reader_ties += 1
    canonical_tied = [
        pair for pair in strict if rows[pair[0]]["canonical"] == rows[pair[1]]["canonical"]
    ]
    canonical_separated = [
        pair for pair in strict if rows[pair[0]]["canonical"] != rows[pair[1]]["canonical"]
    ]
    same_verdict = [
        pair for pair in strict if rows[pair[0]]["pattern"] == rows[pair[1]]["pattern"]
    ]
    cross_verdict = [
        pair for pair in strict if rows[pair[0]]["pattern"] != rows[pair[1]]["pattern"]
    ]
    summaries = {method: pair_summary(strict, method, rows) for method in METHODS}
    subsets = {
        "canonical_tied": canonical_tied,
        "canonical_separated": canonical_separated,
        "same_verdict": same_verdict,
        "cross_verdict": cross_verdict,
    }
    subset_summaries = {
        name: {
            "pairs": len(pairs),
            "methods": {method: pair_summary(pairs, method, rows) for method in METHODS},
        }
        for name, pairs in subsets.items()
    }
    separated_directions = Counter()
    tiebreak_matches_confidence = True
    for i, j, truth in canonical_separated:
        canonical_direction = direction("canonical", rows[i], rows[j])
        confidence_direction = direction("confidence_projection", rows[i], rows[j])
        separated_directions["agree" if confidence_direction == canonical_direction else "tie" if confidence_direction == 0 else "oppose"] += 1
    for i, j, truth in strict:
        if direction("canonical_with_confidence_tiebreak", rows[i], rows[j]) != direction(
            "confidence_projection", rows[i], rows[j]
        ):
            tiebreak_matches_confidence = False
    checks = (
        len(rows) == spec["cases"],
        len(strict) == spec["strict_pairs"],
        reader_ties == spec["reader_ties"],
        len(canonical_tied) == spec["canonical_tied"],
        summaries["canonical"]["agree"] == spec["canonical_agree"],
        summaries["canonical"]["oppose"] == spec["canonical_oppose"],
        len(same_verdict) == spec["same_verdict_pairs"],
        summaries["confidence_projection"]["agree"] == spec["confidence_agree"],
        summaries["confidence_projection"]["tie"] == spec["confidence_tie"],
    )
    if not all(checks):
        raise ValueError("Published-count check failed: " + spec["name"])
    if not tiebreak_matches_confidence:
        raise ValueError("Confidence tie-break differs from confidence projection: " + spec["name"])
    confidence_credit = Fraction(
        2 * summaries["confidence_projection"]["agree"] + summaries["confidence_projection"]["tie"],
        2 * len(strict),
    )
    canonical_credit = Fraction(
        2 * summaries["canonical"]["agree"] + summaries["canonical"]["tie"],
        2 * len(strict),
    )
    tied_confidence = subset_summaries["canonical_tied"]["methods"]["confidence_projection"]
    tied_canonical = subset_summaries["canonical_tied"]["methods"]["canonical"]
    tied_credit_delta = Fraction(
        2 * (tied_confidence["agree"] - tied_canonical["agree"])
        + (tied_confidence["tie"] - tied_canonical["tie"]),
        2 * len(strict),
    )
    separated_confidence = subset_summaries["canonical_separated"]["methods"]["confidence_projection"]
    separated_canonical = subset_summaries["canonical_separated"]["methods"]["canonical"]
    separated_credit_delta = Fraction(
        2 * (separated_confidence["agree"] - separated_canonical["agree"])
        + (separated_confidence["tie"] - separated_canonical["tie"]),
        2 * len(strict),
    )
    credit_delta = confidence_credit - canonical_credit
    if credit_delta != tied_credit_delta + separated_credit_delta:
        raise ValueError("Ordering-credit decomposition differs: " + spec["name"])
    return {
        "cases": len(rows),
        "total_pairs": len(rows) * (len(rows) - 1) // 2,
        "reader_ties": reader_ties,
        "strict_pairs": len(strict),
        "canonical_tied_pairs": len(canonical_tied),
        "canonical_separated_pairs": len(canonical_separated),
        "same_verdict_pairs": len(same_verdict),
        "cross_verdict_pairs": len(cross_verdict),
        "ordering_credit": summaries,
        "subsets": subset_summaries,
        "scoring_step": {
            "confidence_direction_on_canonical_separated_pairs": {
                "agree": separated_directions["agree"],
                "tie": separated_directions["tie"],
                "oppose": separated_directions["oppose"],
            },
            "canonical_with_confidence_tiebreak_equals_confidence_projection": True,
            "confidence_minus_canonical_ordering_credit": float(credit_delta),
            "ordering_credit_delta_from_canonical_tied_pairs": float(tied_credit_delta),
            "ordering_credit_delta_from_canonical_separated_pairs": float(separated_credit_delta),
        },
        "calibration": calibration_summary(rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensory-dir", type=Path, required=True)
    parser.add_argument("--sensory-live", type=Path, required=True)
    parser.add_argument("--expansion-dir", type=Path, required=True)
    parser.add_argument("--expansion-live", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    directories = {
        "sensory_27": (args.sensory_dir, args.sensory_live),
        "expansion_28": (args.expansion_dir, args.expansion_live),
    }
    panels = {}
    for spec in PANELS:
        directory, live_directory = directories[spec["name"]]
        rows = load_panel(directory, live_directory, spec)
        panels[spec["name"]] = {
            "predictions_sha256": spec["predictions_sha256"],
            "references_sha256": spec["references_sha256"],
            **analyse_panel(rows, spec),
        }
    result = {
        "schema": POLICY,
        "analyzer_sha256": digest(Path(__file__).read_bytes()),
        "panels": panels,
        "scope": "Aggregate-only post-hoc decomposition of two exposed same-source on006648 panels; no new judgments or ratings.",
        "limits": [
            "Confidence projection is uncalibrated and self-reported; mapped MAE assumes an affine scale alignment and is descriptive.",
            "Panels reuse a source, poem types and likely the same reader pool; panel-level counts share readers and are not independent experiments.",
            "The tie-break equivalence is observed on these two selected development panels and does not establish a general scoring rule.",
            "No individual poems, predictions, leaf evidence or reader ratings are published.",
        ],
    }
    payload = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as handle:
        handle.write(payload)
    print("aggregate_sha256", digest(payload))


if __name__ == "__main__":
    main()
