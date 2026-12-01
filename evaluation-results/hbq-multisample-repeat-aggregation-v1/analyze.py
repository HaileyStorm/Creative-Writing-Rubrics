"""Retrospective common-repeat-subset summaries from pinned selective inputs."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import importlib.util
from itertools import combinations
import json
import math
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
POLICY = "historical_multisample_repeat_aggregation_v1"
READER = "evaluation-results/hbq-multisample-human-direction-v1/analyze.py"
READER_SHA = "4c4aab65fc660862597efda95d518f48710e613c7b9f80e29b48ad49feb05fb5"
PROFILE = "evaluation-results/hbq-multisample-human-direction-v1/profile.json"
PROFILE_SHA = "d1e9d5cc3432f5edaeba63f2c4d74fba0dac87364f26ad8f3f1bc08f123c8767"
BASELINE = "hbq_short_story_batch32"
ARMS = {BASELINE, "compact_analytic", "holistic_anchored", "cambridge_igcse_0500_p2_mj_2024",
        "naplan_narrative_2022", "oregon_narrative_2017"}
COHORTS = {"original_rubric_v1_0_0": 6, "v8_rubric_v1_2_1": 5}
LIMITS = [
    "Already exposed historical development; retrospective, not confirmation, confidence intervals or an optimal repeat count.",
    "One common repeat-position subset is used across items and arms; schedule indices need not be synchronized independent trials.",
    "The 5/10/10/5/1 subsets overlap; their distributions describe this finite retained panel, not independent votes.",
    "Original and later rubric cohorts are disjoint and never pooled; version and item composition are confounded.",
    "Pairs share items/prompts and most compare different originating prompts; no pair-IID or controlled same-prompt preference claim.",
    "The reference is the inherited human_overall aggregate, not raw ballots or a direct human preference measurement.",
    "Historical compact/holistic genre-applicability limits and saved model/native/tool qualifications are inherited, not repaired or upgraded.",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load_reader(repository=REPO):
    """Execute exactly the reviewed reader bytes, not a later file reread."""
    path = repository / READER
    code, profile_raw = path.read_bytes(), (repository / PROFILE).read_bytes()
    require(sha(code) == READER_SHA and sha(profile_raw) == PROFILE_SHA, "Reviewed reader/profile changed")
    spec = importlib.util.spec_from_file_location("pinned_repeat_direction_reader", path)
    reader = importlib.util.module_from_spec(spec)
    exec(compile(code, str(path), "exec"), reader.__dict__)
    profile = json.loads(profile_raw)
    require(profile["policy"] == "historical_multisample_human_direction_v1", "Reader policy differs")
    return reader, profile, {path: code, repository / PROFILE: profile_raw}


def rank(values):
    return [sum(other < value for other in values) + Fraction(sum(other == value for other in values) + 1, 2)
            for value in values]


def rho(left, right):
    require(len(left) == len(right), "Correlation vector lengths differ")
    a, b = rank(left), rank(right)
    n = len(a)
    u = n * sum(value * value for value in a) - sum(a) ** 2
    v = n * sum(value * value for value in b) - sum(b) ** 2
    return (float(n * sum(x * y for x, y in zip(a, b)) - sum(a) * sum(b)) / math.sqrt(float(u * v))
            if u > 0 and v > 0 else None)


def summary(values):
    defined = [value for value in values if value is not None]
    return {"defined": len(defined), "undefined": len(values) - len(defined),
            "mean": sum(defined) / len(defined) if defined else None,
            "min": min(defined) if defined else None, "max": max(defined) if defined else None}


def calculate(panel, cohorts, human, direction_table):
    require(set(panel) == ARMS and set(cohorts) == set(COHORTS), "Arm/cohort geometry differs")
    require(all(len(items) == COHORTS[name] and len(set(items)) == len(items) for name, items in cohorts.items()),
            "Cohort size or uniqueness differs")
    all_items = [item for items in cohorts.values() for item in items]
    require(len(set(all_items)) == 11 and set(human) == set(all_items), "Cohorts overlap or reference membership differs")
    require(all(set(by_item) == set(all_items) and all(len(scores) == 5 and
                all(type(value) is Fraction for value in scores) for scores in by_item.values())
                for by_item in panel.values()) and all(type(value) is Fraction for value in human.values()),
            "Complete exact five-repeat panel required")
    rows, paired = [], {}
    for cohort, items in cohorts.items():
        for arm, by_item in panel.items():
            for k in range(1, 6):
                correlations, correct, ties = [], [], []
                for subset in combinations(range(5), k):
                    scores = {item: sum((by_item[item][index] for index in subset), Fraction()) / k for item in items}
                    value = rho([scores[item] for item in items], [human[item] for item in items])
                    correlations.append(value)
                    paired[(cohort, k, subset, arm)] = value
                    table = direction_table(items, scores, human)
                    rate = table["correct_rate_on_strict_reference_pairs"]
                    correct.append(float(Fraction(rate["numerator"], rate["denominator"])) if rate else None)
                    ties.append(table["model_ties_on_strict_reference_pairs"])
                rows.append({"cohort": cohort, "arm": arm, "k": k, "subsets": len(correlations),
                             "spearman": summary(correlations),
                             "correct_rate_on_strict_human_pairs": summary(correct),
                             "model_tie_count_on_strict_human_pairs": summary(ties)})
    contrasts = []
    for cohort in cohorts:
        for arm in panel:
            if arm == BASELINE:
                continue
            for k in range(1, 6):
                differences = []
                for subset in combinations(range(5), k):
                    other, base = paired[(cohort, k, subset, arm)], paired[(cohort, k, subset, BASELINE)]
                    differences.append(other - base if other is not None and base is not None else None)
                contrasts.append({"cohort": cohort, "arm": arm, "baseline": BASELINE, "k": k,
                                  "spearman_difference_arm_minus_hbq": summary(differences)})
    require(len(rows) == 60 and len(contrasts) == 50, "Output geometry differs")
    return rows, contrasts


def write_exclusive(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    require(path.read_bytes() == raw, "Output readback differs")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--frozen-contract", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args(argv)
    source, frozen, output = args.source_root.resolve(), args.frozen_contract.resolve(), args.output_root.resolve()
    require(not output.exists() and all(not output.is_relative_to(root) and not root.is_relative_to(output)
            for root in (REPO, source, frozen.parent)), "Fresh output outside repository and inputs required")
    code = Path(__file__).read_bytes()
    reader, profile, tracked_reader = load_reader()
    # This exact source-bound reader enforces original frozen-path provenance
    # and selective aggregate projection. Never replace it with a broad decoder.
    panel, _prompts, cohorts, human, tracked = reader.load_inputs(source, frozen, profile)
    rows, contrasts = calculate(panel, cohorts, human, reader.direction_table)
    report = {"schema_version": 1, "policy": POLICY, "state": "retrospective_repeat_subset_curve",
              "implementation_sha256": sha(code), "reader_sha256": READER_SHA, "reader_profile_sha256": PROFILE_SHA,
              "source_pins": profile["source_pins"], "frozen_contract": profile["frozen_contract"],
              "rows": rows, "paired_vs_hbq": contrasts, "limits": LIMITS,
              "human_reference_aggregate_decoded": True, "raw_human_ratings_decoded": False,
              "prose_or_responses_decoded": False, "native_replayed": False,
              "provider_calls_made": 0, "new_provider_votes": 0}
    report_raw = canonical(report)
    require(all(path.read_bytes() == raw for path, raw in {**tracked_reader, **tracked}.items()) and
            Path(__file__).read_bytes() == code, "Source changed during analysis")
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in {"report.json": report_raw, "analyze.py": code,
                      "reader-profile.json": tracked_reader[REPO / PROFILE]}.items():
        write_exclusive(output / name, raw)
    terminal = {"policy": POLICY, "state": "completed", "completed_utc": datetime.now(timezone.utc).isoformat(),
                "report_sha256": sha(report_raw), "implementation_sha256": sha(code),
                "reader_sha256": READER_SHA, "reader_profile_sha256": PROFILE_SHA,
                "rows": 60, "paired_contrast_rows": 50, "provider_calls_made": 0, "new_provider_votes": 0}
    write_exclusive(output / "terminal.json", canonical(terminal))
    print(json.dumps(terminal, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
