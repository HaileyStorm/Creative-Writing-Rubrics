"""Add the 2026-12-16 StoryER WP200 pilot aggregate files to the selected index."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PINS = {
    "previous": "028c4e511688a5afc94836490e4cedb125e2cd3225c70a5a9e2e4539b559ba76",
    "bootstrap": "7d02cd3615bcdafca8fe8cc0cf0c9389a8619d96b830c26546dc369484cec0b2",
    "disagreement": "955e3df81675b6ff97206a29036ff260ec0570d397de7f12ad127c5ea0c067f3",
    "distribution": "6ddbd51332522d7550def5bdab315966aad92c4d1d06909f333ce6c0c746b36f",
}

STORYER_ROOT = "storyer-wp200-pilot-20261216"
METHODS = ("cwr", "direct", "words")
COMPARISONS = {
    "cwr_vs_direct": ("cwr", "direct"),
    "cwr_vs_words": ("cwr", "words"),
    "direct_vs_words": ("direct", "words"),
}
COMPARISON_COUNTS = (
    "left_correct",
    "right_correct",
    "left_correct_when_right_ties",
    "right_correct_when_left_ties",
    "left_ties_right_strict",
    "right_ties_left_strict",
    "same_prediction",
    "strict_disagreements",
)

# Historical v23 and v28 pinned two JSON files over CRLF bytes. Git normalizes
# them to LF, so the predecessor chain runs against an isolated copy with only
# these two legacy byte forms restored. The original checkout is never changed.
LEGACY_CRLF = {
    "hbq-hanna-external-qwen-20261216/split-overlap-v1.json": {
        "lf_sha256": "d8e3b61ded9dc3c0cd85ecc60864f9bc5e466f6967bcdf84ee711e96e6d8542a",
        "crlf_sha256": "f0ab90ac2f893fa63105ce47d5ce2cf056263b814213c536768ccb5ef04959e8",
    },
    "hbq-kyoto-author-reader-20261216/result.json": {
        "lf_sha256": "09da3fa18d798551e7c3e14d8300f8b8d5eda0bf780941279c9dc0466607ad88",
        "crlf_sha256": "edf38eeda6952a54327cb9269d1656846e9233cc6a2d3aadbc4b4b5660662b30",
    },
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_pinned(path, expected, label):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError("Changed source: " + label)
    return raw


def check_close(actual, expected, label):
    if not math.isclose(actual, expected, rel_tol=0, abs_tol=1e-12):
        raise ValueError(label + " differs")


def build_previous_index(root):
    previous_path = root / "competitor-interim-20261214/benchmark_index_v33.py"
    read_pinned(previous_path, PINS["previous"], "previous")
    with tempfile.TemporaryDirectory(prefix="cwr-index-v34-") as temporary:
        shadow = Path(temporary) / "evaluation-results"
        shutil.copytree(root, shadow, copy_function=shutil.copyfile)
        for relative, pins in LEGACY_CRLF.items():
            raw = (root / relative).read_bytes()
            observed = digest(raw)
            if observed == pins["lf_sha256"] and b"\r" not in raw:
                compatible = raw.replace(b"\n", b"\r\n")
            elif observed == pins["crlf_sha256"] and b"\r\n" in raw:
                compatible = raw
            else:
                raise ValueError("Unexpected legacy bytes: " + relative)
            if digest(compatible) != pins["crlf_sha256"]:
                raise ValueError("Legacy CRLF pin does not reconcile: " + relative)
            (shadow / relative).write_bytes(compatible)
        previous_shadow = shadow / "competitor-interim-20261214/benchmark_index_v33.py"
        completed = subprocess.run(
            [sys.executable, str(previous_shadow), "--evaluation-root", str(shadow)],
            capture_output=True,
        )
        if completed.returncode:
            raise RuntimeError(
                "Previous index failed: " + completed.stderr.decode("utf-8", "replace")
            )
        if temporary.encode("utf-8") in completed.stdout:
            raise ValueError("Temporary path leaked into previous index")
        prior = json.loads(completed.stdout)
    if prior.get("schema") != "cwr_selected_competitor_index_v33":
        raise ValueError("Previous index differs")
    return prior


def parse_credit(value, strict_pairs, label):
    if not isinstance(value, str) or value.count("/") != 1:
        raise ValueError(label + " credit format differs")
    numerator, denominator = value.split("/")
    if not numerator.isdigit() or not denominator.isdigit():
        raise ValueError(label + " credit format differs")
    if int(denominator) != strict_pairs:
        raise ValueError(label + " credit denominator differs")
    fraction = Fraction(int(numerator), strict_pairs)
    if not 0 <= fraction <= 1:
        raise ValueError(label + " credit range differs")
    return int(numerator)


def validate_storyer(bootstrap, disagreement, distribution):
    strict = bootstrap.get("strict_reference_pairs")
    if (
        bootstrap.get("planned_stories"),
        bootstrap.get("matched_stories"),
        strict,
    ) != (12, 11, 47):
        raise ValueError("StoryER bootstrap coverage differs")
    if (
        bootstrap.get("policy"),
        bootstrap.get("bootstrap_draws"),
        bootstrap.get("seed"),
        bootstrap.get("zero_strict_pair_draws"),
    ) != ("storyer_story_bootstrap_sensitivity_v1", 10000, 20261216, 0):
        raise ValueError("StoryER bootstrap policy or draws differ")

    if (
        disagreement.get("policy"),
        disagreement.get("planned_stories"),
        disagreement.get("completed_stories"),
        disagreement.get("strict_reference_pairs"),
        disagreement.get("reference_tied_pairs"),
    ) != ("storyer_matched_disagreements_v2", 12, 11, 47, 8):
        raise ValueError("StoryER disagreement coverage differs")

    if (
        distribution.get("policy"),
        distribution.get("planned"),
        distribution.get("matched"),
    ) != ("storyer_matched_score_distribution_v1", 12, 11):
        raise ValueError("StoryER score-distribution coverage differs")
    freeze = distribution.get("freeze_sha256")
    if (
        not isinstance(freeze, str)
        or len(freeze) != 64
        or any(character not in "0123456789abcdef" for character in freeze)
    ):
        raise ValueError("StoryER score-distribution freeze hash differs")

    observed = bootstrap.get("observed_credit")
    predicted = disagreement.get("predicted_pair_credits")
    if not isinstance(observed, dict) or set(observed) != set(METHODS):
        raise ValueError("StoryER observed-credit inventory differs")
    if not isinstance(predicted, dict) or set(predicted) != set(METHODS):
        raise ValueError("StoryER predicted-credit inventory differs")
    numerators = {}
    for name in METHODS:
        numerators[name] = parse_credit(observed[name], strict, "StoryER " + name)
        if predicted[name] != str(numerators[name]):
            raise ValueError("StoryER predicted credit differs: " + name)

    comparisons = disagreement.get("comparisons")
    if not isinstance(comparisons, dict) or set(comparisons) != set(COMPARISONS):
        raise ValueError("StoryER comparison inventory differs")
    ties = {}
    for key, (left, right) in COMPARISONS.items():
        row = comparisons[key]
        if not isinstance(row, dict) or set(row) != set(COMPARISON_COUNTS):
            raise ValueError("StoryER comparison fields differ: " + key)
        if any(type(row[field]) is not int or row[field] < 0 for field in COMPARISON_COUNTS):
            raise ValueError("StoryER comparison counts differ: " + key)
        if row["strict_disagreements"] != row["left_correct"] + row["right_correct"]:
            raise ValueError("StoryER strict disagreement accounting differs: " + key)
        if (
            row["same_prediction"]
            + row["strict_disagreements"]
            + row["left_ties_right_strict"]
            + row["right_ties_left_strict"]
        ) != strict:
            raise ValueError("StoryER comparison pair total differs: " + key)
        if row["left_correct_when_right_ties"] > row["right_ties_left_strict"]:
            raise ValueError("StoryER right-tie credit exceeds tie count: " + key)
        if row["right_correct_when_left_ties"] > row["left_ties_right_strict"]:
            raise ValueError("StoryER left-tie credit exceeds tie count: " + key)
        for name, count in (
            (left, row["left_ties_right_strict"]),
            (right, row["right_ties_left_strict"]),
        ):
            if name in ties and ties[name] != count:
                raise ValueError("StoryER strict tie counts disagree: " + name)
            ties[name] = count
    if set(ties) != set(METHODS):
        raise ValueError("StoryER tie inventory differs")

    correct_strict = {}
    for name in METHODS:
        credit_twice = 2 * numerators[name]
        if ties[name] % 2 or credit_twice < ties[name]:
            raise ValueError("StoryER tie credit differs: " + name)
        correct_strict[name] = (credit_twice - ties[name]) // 2
        if not 0 <= correct_strict[name] <= strict - ties[name]:
            raise ValueError("StoryER strict-correct count differs: " + name)

    for key, (left, right) in COMPARISONS.items():
        row = comparisons[key]
        from_left = (
            correct_strict[left]
            - row["left_correct"]
            - row["left_correct_when_right_ties"]
        )
        from_right = (
            correct_strict[right]
            - row["right_correct"]
            - row["right_correct_when_left_ties"]
        )
        if from_left != from_right or not 0 <= from_left <= row["same_prediction"]:
            raise ValueError("StoryER same-prediction credit disagrees: " + key)
        both_wrong = row["same_prediction"] - from_left
        total = (
            from_left
            + both_wrong
            + row["left_correct"]
            + row["right_correct"]
            + row["left_correct_when_right_ties"]
            + (row["right_ties_left_strict"] - row["left_correct_when_right_ties"])
            + row["right_correct_when_left_ties"]
            + (row["left_ties_right_strict"] - row["right_correct_when_left_ties"])
        )
        if total != strict:
            raise ValueError("StoryER comparison recount differs: " + key)

    differences = bootstrap.get("differences")
    if not isinstance(differences, dict) or set(differences) != {
        "cwr_minus_direct",
        "cwr_minus_words",
    }:
        raise ValueError("StoryER bootstrap contrast inventory differs")
    for key, left, right in (
        ("cwr_minus_direct", "cwr", "direct"),
        ("cwr_minus_words", "cwr", "words"),
    ):
        row = differences[key]
        if not isinstance(row, dict) or set(row) != {
            "observed",
            "conditional_percentile_95",
        }:
            raise ValueError("StoryER bootstrap contrast fields differ: " + key)
        expected = float(Fraction(numerators[left] - numerators[right], strict))
        observed_difference = row["observed"]
        if not isinstance(observed_difference, (int, float)) or isinstance(
            observed_difference, bool
        ):
            raise ValueError("StoryER bootstrap observed difference differs: " + key)
        check_close(observed_difference, expected, "StoryER " + key + " observed")
        interval = row["conditional_percentile_95"]
        if (
            not isinstance(interval, list)
            or len(interval) != 2
            or not all(
                isinstance(bound, (int, float)) and not isinstance(bound, bool)
                for bound in interval
            )
            or not -1 <= interval[0] <= interval[1] <= 1
        ):
            raise ValueError("StoryER bootstrap interval differs: " + key)
        if not interval[0] - 1e-12 <= observed_difference <= interval[1] + 1e-12:
            raise ValueError("StoryER bootstrap interval excludes observed value: " + key)

    scales = distribution.get("scales")
    if not isinstance(scales, dict) or set(scales) != {"cwr", "direct"}:
        raise ValueError("StoryER score-distribution scale inventory differs")
    matched = distribution["matched"]
    if matched * (matched - 1) // 2 != 55:
        raise ValueError("StoryER all-pair total differs")
    if strict + disagreement["reference_tied_pairs"] != 55:
        raise ValueError("StoryER strict/reference-tie pair accounting differs")

    cwr = scales["cwr"]
    if (
        cwr.get("n"),
        cwr.get("scale"),
        cwr.get("distinct"),
        cwr.get("exact_floor"),
        cwr.get("exact_ceiling"),
        cwr.get("within_5_percent_floor"),
        cwr.get("within_5_percent_ceiling"),
        cwr.get("tied_pairs_all_55"),
    ) != (11, [0, 100], 11, 0, 0, 0, 0, 0):
        raise ValueError("StoryER CWR score distribution differs")
    if ties["cwr"] != 0 or cwr["tied_pairs_all_55"] != 0:
        raise ValueError("StoryER CWR pair ties disagree")

    direct = scales["direct"]
    if (direct.get("n"), direct.get("scale")) != (11, [1, 5]):
        raise ValueError("StoryER direct scale differs")
    raw_counts = direct.get("score_counts")
    if not isinstance(raw_counts, dict):
        raise ValueError("StoryER direct score counts differ")
    counts = {}
    for score, count in raw_counts.items():
        if (
            not isinstance(score, str)
            or not score.isdigit()
            or type(count) is not int
            or count < 0
        ):
            raise ValueError("StoryER direct score counts differ")
        if not 1 <= int(score) <= 5:
            raise ValueError("StoryER direct score outside scale")
        counts[int(score)] = count
    if sum(counts.values()) != direct["n"]:
        raise ValueError("StoryER direct score counts do not sum to n")
    margin = Fraction(5 - 1, 1) * Fraction(5, 100)
    expected_direct = (
        sum(1 for count in counts.values() if count > 0),
        sum(count * (count - 1) // 2 for count in counts.values()),
        counts.get(1, 0),
        counts.get(5, 0),
        sum(count for score, count in counts.items() if Fraction(score) <= 1 + margin),
        sum(count for score, count in counts.items() if Fraction(score) >= 5 - margin),
    )
    declared_direct = (
        direct.get("distinct"),
        direct.get("tied_pairs_all_55"),
        direct.get("exact_floor"),
        direct.get("exact_ceiling"),
        direct.get("within_5_percent_floor"),
        direct.get("within_5_percent_ceiling"),
    )
    if declared_direct != expected_direct:
        raise ValueError("StoryER direct score distribution differs")
    if ties["direct"] != 10 or direct["tied_pairs_all_55"] - ties["direct"] != 1:
        raise ValueError("StoryER direct pair ties disagree")
    if not 0 <= direct["tied_pairs_all_55"] - ties["direct"] <= disagreement[
        "reference_tied_pairs"
    ]:
        raise ValueError("StoryER reference-tie overlap differs")
    if ties["words"] != 0:
        raise ValueError("StoryER word-count strict ties differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation-root", type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    prior = build_previous_index(root)
    bootstrap = json.loads(
        read_pinned(
            root / STORYER_ROOT / "bootstrap-v1.json", PINS["bootstrap"], "bootstrap"
        )
    )
    disagreement = json.loads(
        read_pinned(
            root / STORYER_ROOT / "disagreement-v2.json",
            PINS["disagreement"],
            "disagreement",
        )
    )
    distribution = json.loads(
        read_pinned(
            root / STORYER_ROOT / "score-distribution.json",
            PINS["distribution"],
            "score-distribution",
        )
    )
    validate_storyer(bootstrap, disagreement, distribution)
    result = {
        "schema": "cwr_selected_competitor_index_v34",
        "base_index_v33": prior,
        "storyer_wp200_pilot": {
            "bootstrap_sha256": PINS["bootstrap"],
            "disagreement_sha256": PINS["disagreement"],
            "score_distribution_sha256": PINS["distribution"],
            "bootstrap": bootstrap,
            "disagreement": disagreement,
            "score_distribution": distribution,
            "comparability": "Post-hoc analysis of 11 completed stories from a 12-story development pilot using author-file reference ordering; stories share reference readers and provisional context links, and the source-to-human scale transformation is unknown.",
        },
        "legacy_pin_compatibility": {
            "mode": "isolated CRLF-compatible copy for unchanged historical v23 and v28 pins",
            "sources": [
                {"path": relative, **pins} for relative, pins in LEGACY_CRLF.items()
            ],
        },
        "scope": "Selected source-bound comparisons; the StoryER WP200 pilot is a development study with case 32 missing and is not an independent confirmation cohort.",
        "limits": "Checks published aggregate geometry, arithmetic, credits, strict-tie partitions and score endpoints only, not private inputs, native provider calls, rater identity or independent confirmation. The mechanics-omitted pair credit and zero predicted-tie count appear in the linked study README but are not derivable from these three aggregates. No canonical score or default changes follow.",
    }
    sys.stdout.buffer.write(
        (
            json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
            + "\n"
        ).encode()
    )


if __name__ == "__main__":
    main()
