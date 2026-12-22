"""Quantify binary rubric-leaf saturation against graded vividness on two reader-imagery panels."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


POLICY = "cwr_poetry_imagery_presence_vs_vividness_v1"
ALLOWED_STATES = {"YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS"}
IDENTITY = ("case_id", "ordinal", "item_id", "type", "block", "story_sha256")
PANELS = (
    {
        "name": "sensory_27",
        "cases": 27,
        "receipts": 81,
        "predictions_sha256": "939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69",
        "references_sha256": "ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45",
    },
    {
        "name": "expansion_28",
        "cases": 28,
        "receipts": 56,
        "predictions_sha256": "82380c962d2b3892b949ee8f77f242569016bdce2b34789b23b17b118acf7817",
        "references_sha256": "6314498344bce861a89f67cc3c97ef3f018fbe7d901431cb31775ee150b0d1ba",
    },
)
METHODS = ("canonical", "direct", "words", "yes_leaf_count")


def digest(raw):
    return sha256(raw).hexdigest()


def read_pinned(path, expected, label):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError("Changed source: " + label)
    return raw


def sign(left, right):
    return (left > right) - (left < right)


def label(value):
    return format(float(value), "g")


def pair_summary(counts, total):
    agree, tie, oppose = counts[2], counts[1], counts[0]
    if agree + tie + oppose != total:
        raise ValueError("Pair accounting differs")
    credit = float(Fraction(2 * agree + tie, 2 * total)) if total else None
    return {"agree": agree, "tie": tie, "oppose": oppose, "ordering_credit": credit}


def pair_outcome(pairs, key, rows):
    counts = Counter()
    for i, j, truth in pairs:
        counts[1 + sign(rows[i][key], rows[j][key]) * truth] += 1
    return pair_summary(counts, len(pairs))


def load_panel(directory, spec):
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
        or len(predicted.get("rows", [])) != spec["cases"]
    ):
        raise ValueError("Prediction coverage differs: " + spec["name"])
    if reference.get("predictions_sha256") != spec["predictions_sha256"]:
        raise ValueError("Reference binding differs: " + spec["name"])
    case_means = reference.get("case_means")
    if not isinstance(case_means, list) or len(case_means) != spec["cases"]:
        raise ValueError("Reference coverage differs: " + spec["name"])
    prediction_rows = predicted["rows"]
    leaves = sorted(prediction_rows[0]["cwr"]["states"])
    if len(leaves) != 6:
        raise ValueError("Leaf bank differs: " + spec["name"])
    rows = []
    for produced, observed in zip(prediction_rows, case_means, strict=True):
        if any(produced.get(key) != observed.get(key) for key in IDENTITY):
            raise ValueError("Case identity differs: " + spec["name"])
        states = produced["cwr"]["states"]
        if sorted(states) != leaves or any(
            state not in ALLOWED_STATES for state in states.values()
        ):
            raise ValueError("Leaf states differ: " + spec["name"])
        mean = observed["panels"]["all_behavioral"]["mean_exact"]
        if (
            produced["cwr"].get("score") is None
            or produced["direct"].get("score") is None
            or mean is None
        ):
            raise ValueError("Missing common support: " + spec["name"])
        pattern = tuple(states[leaf] for leaf in leaves)
        rows.append(
            {
                "canonical": Fraction(str(produced["cwr"]["score"])),
                "direct": Fraction(str(produced["direct"]["score"])),
                "words": Fraction(str(produced["words"])),
                "yes_leaf_count": Fraction(sum(1 for state in pattern if state == "YES")),
                "reader": Fraction(str(mean)),
                "pattern": pattern,
                "story_sha256": produced["story_sha256"],
            }
        )
    return leaves, rows


def oracle_pattern_order(rows, strict, patterns):
    best = None
    for assignment in product(range(len(patterns)), repeat=len(patterns)):
        ranks = {pattern: value for pattern, value in zip(patterns, assignment)}
        counts = Counter()
        for i, j, truth in strict:
            direction = sign(
                Fraction(ranks[rows[i]["pattern"]]), Fraction(ranks[rows[j]["pattern"]])
            )
            counts[1 + direction * truth] += 1
        credit = Fraction(2 * counts[2] + counts[1], 2 * len(strict))
        if best is None or credit > best[0]:
            best = (credit, counts[2], counts[1], counts[0])
    return {
        "agree": best[1],
        "tie": best[2],
        "oppose": best[3],
        "ordering_credit": float(best[0]),
        "note": "Post-hoc optimistic best weak order of saved verdict patterns; not a deployable method.",
    }


def analyse_panel(leaves, rows):
    total_pairs = len(rows) * (len(rows) - 1) // 2
    strict = []
    reader_ties = 0
    for i, j in combinations(range(len(rows)), 2):
        truth = sign(rows[i]["reader"], rows[j]["reader"])
        if not truth:
            reader_ties += 1
            continue
        strict.append((i, j, truth))

    patterns = sorted({row["pattern"] for row in rows})
    pattern_counts = Counter(row["pattern"] for row in rows)
    canonical_counts = Counter(label(row["canonical"]) for row in rows)
    direct_counts = Counter(label(row["direct"]) for row in rows)
    tied = [pair for pair in strict if rows[pair[0]]["canonical"] == rows[pair[1]]["canonical"]]
    separated = [
        pair for pair in strict if rows[pair[0]]["canonical"] != rows[pair[1]]["canonical"]
    ]
    within_pattern = sum(
        1 for i, j, truth in strict if rows[i]["pattern"] == rows[j]["pattern"]
    )
    result = {
        "cases": len(rows),
        "total_pairs": total_pairs,
        "reader_tie_pairs": reader_ties,
        "strict_reader_pairs": len(strict),
        "distinct_reader_means": len({row["reader"] for row in rows}),
        "leaf_dispositions": {
            leaf: {
                state: sum(1 for row in rows if row["pattern"][index] == state)
                for state in sorted({row["pattern"][index] for row in rows})
            }
            for index, leaf in enumerate(leaves)
        },
        "distinct_verdict_patterns": len(patterns),
        "pattern_case_counts": sorted(pattern_counts.values()),
        "canonical_score_counts": dict(sorted(canonical_counts.items())),
        "exact_score_ceiling_cases": sum(row["canonical"] == 100 for row in rows),
        "exact_score_floor_cases": sum(row["canonical"] == 0 for row in rows),
        "direct_score_counts": dict(sorted(direct_counts.items())),
        "methods": {key: pair_outcome(strict, key, rows) for key in METHODS},
        "conditional_on_canonical": {
            "tied_pairs": len(tied),
            "tied_subset": {
                key: pair_outcome(tied, key, rows)
                for key in ("direct", "words", "yes_leaf_count")
            },
            "strict_pairs": len(separated),
            "strict_subset": {
                key: pair_outcome(separated, key, rows)
                for key in ("direct", "words", "yes_leaf_count")
            },
        },
        "verdict_pattern_bound": {
            "within_pattern_strict_pairs": within_pattern,
            "post_hoc_best_pattern_order": oracle_pattern_order(rows, strict, patterns),
        },
    }
    return result, pattern_counts, Counter(canonical_counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensory-dir", type=Path, required=True)
    parser.add_argument("--expansion-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    directories = {
        "sensory_27": args.sensory_dir,
        "expansion_28": args.expansion_dir,
    }
    panels = {}
    combined_leaves = None
    combined_patterns = Counter()
    combined_canonical = Counter()
    seen_stories = set()
    for spec in PANELS:
        leaves, rows = load_panel(directories[spec["name"]], spec)
        if panels and leaves != combined_leaves:
            raise ValueError("Leaf banks differ across panels")
        combined_leaves = leaves
        overlap = seen_stories & {row["story_sha256"] for row in rows}
        if overlap:
            raise ValueError("Panels overlap on story hashes")
        seen_stories |= {row["story_sha256"] for row in rows}
        summary, pattern_counts, canonical_counts = analyse_panel(leaves, rows)
        panels[spec["name"]] = {
            "predictions_sha256": spec["predictions_sha256"],
            "references_sha256": spec["references_sha256"],
            **summary,
        }
        combined_patterns.update(pattern_counts)
        combined_canonical.update(canonical_counts)

    combined_leaf_counts = {
        leaf: {
            state: sum(
                panel["leaf_dispositions"][leaf].get(state, 0) for panel in panels.values()
            )
            for state in sorted(
                {
                    state
                    for panel in panels.values()
                    for state in panel["leaf_dispositions"][leaf]
                }
            )
        }
        for leaf in combined_leaves
    }
    result = {
        "schema": POLICY,
        "analyzer_sha256": digest(Path(__file__).read_bytes()),
        "panels": panels,
        "combined_descriptive": {
            "cases": sum(panel["cases"] for panel in panels.values()),
            "exact_score_ceiling_cases": sum(
                panel["exact_score_ceiling_cases"] for panel in panels.values()
            ),
            "leaf_dispositions": combined_leaf_counts,
            "distinct_verdict_patterns": len(combined_patterns),
            "pattern_case_counts": sorted(combined_patterns.values()),
            "canonical_score_counts": dict(sorted(combined_canonical.items())),
            "panel_story_hash_overlap": 0,
        },
        "scope": "Aggregate-only post-hoc diagnosis of two exposed same-source on006648 development panels; panel-level statistics are reported separately.",
        "limits": [
            "Uses saved predictions and reader means only; no new model judgments, human ratings, native receipt replay or private source reconstruction.",
            "Small selected same-source panels with shared readers and differing run conditions; intervals and general-population claims are not computed here.",
            "The six-leaf projection is not the complete CWR poetry rubric, and reader imagery means are not a global literary-quality reference.",
            "The post-hoc verdict-pattern ordering is an optimistic in-sample fit, not a method or evidence of generalization.",
            "Individual poems, model responses, leaf evidence and individual ratings remain private.",
        ],
    }
    payload = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as handle:
        handle.write(payload)
    print("aggregate_sha256", digest(payload))
    print("cases", result["combined_descriptive"]["cases"])


if __name__ == "__main__":
    main()
