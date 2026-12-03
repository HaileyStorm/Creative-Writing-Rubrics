"""Exact public-aggregate decomposition; no historical imports or private inputs."""
import argparse
import hashlib
import json
import os
import re
import stat
from fractions import Fraction
from pathlib import Path

STATES = ("YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS")
COHORTS = ("original_rubric_v1_0_0", "v8_rubric_v1_2_1")
PROTOCOL_SHA = "253a772ea291a3b86dd51a9935c669afd3e08b543e40c59f900e6dd7e9d27f70"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, message="Integer count required"):
    require(type(value) is int and value >= 0, message)
    return value


def fraction(value):
    require(isinstance(value, dict) and set(value) == {"numerator", "denominator"},
            "Exact fraction shape differs")
    n, d = value["numerator"], value["denominator"]
    require(type(n) is int and type(d) is int and d > 0, "Invalid fraction")
    return Fraction(n, d)


def pairs_object(entries):
    out = {}
    for key, value in entries:
        require(key not in out, "Duplicate JSON key")
        out[key] = value
    return out


def parse(raw):
    def bad_constant(_):
        raise ValueError("Nonfinite JSON constant")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs_object,
                      parse_constant=bad_constant)


def encode(value):
    if isinstance(value, Fraction):
        return {"numerator": value.numerator, "denominator": value.denominator}
    raise TypeError(type(value).__name__)


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False,
                       default=encode) + "\n").encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def plain(path, directory=False):
    require(path.is_absolute() and ".." not in path.parts, "Plain absolute path required")
    for node in [*reversed(path.parents), path]:
        info = os.lstat(node)
        require(not stat.S_ISLNK(info.st_mode)
                and not (getattr(info, "st_file_attributes", 0) & 0x400),
                "Reparse/link path refused")
    mode = os.lstat(path).st_mode
    require(stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode),
            "Unexpected filesystem node type")


def describe(metrics):
    """Validate frozen count relations, then summarize symmetric endpoint retention."""
    n = integer(metrics["subjects"])
    require(n > 0, "Empty subjects")
    labels, pairs = 5 * n, 10 * n
    require(metrics["raw_labels"] == labels and metrics["repeat_pairs"] == pairs,
            "Complete five-repeat geometry differs")
    table = metrics["label_cross_tab"]
    require(type(table) is list and len(table) == 4
            and all(type(row) is list and len(row) == 4 for row in table),
            "Four-state table shape differs")
    for row in table:
        for value in row:
            integer(value)
    require(sum(map(sum, table)) == pairs, "Pair total differs")
    counts = metrics["state_counts"]
    require(set(counts) == set(STATES), "State-count keys differ")
    for value in counts.values():
        integer(value)
    require(sum(counts.values()) == labels, "Label total differs")
    endpoint = {s: sum(table[i]) + sum(row[i] for row in table)
                for i, s in enumerate(STATES)}
    require(all(endpoint[s] == 4 * counts[s] for s in STATES),
            "Cross-tab endpoints differ from four appearances per raw label")
    prevalence = {s: Fraction(counts[s], labels) for s in STATES}
    require(set(metrics["state_fractions"]) == set(STATES)
            and all(fraction(metrics["state_fractions"][s]) == prevalence[s] for s in STATES),
            "Frozen prevalence differs")
    same = sum(table[i][i] for i in range(4))
    po = Fraction(same, pairs)
    pe = sum((p * p for p in prevalence.values()), Fraction(0))
    require(integer(metrics["same_label_pairs"]) == same
            and fraction(metrics["observed_agreement"]) == po
            and fraction(metrics["marginal_chance_agreement"]) == pe,
            "Frozen observed/prevalence relation differs")
    kappa = (po - pe) / (1 - pe) if pe != 1 else None
    if kappa is None:
        require(metrics["fleiss_form_kappa"] is None
                and metrics["kappa_status"] == "undefined_single_category_margin",
                "Undefined parent kappa differs")
    else:
        require(fraction(metrics["fleiss_form_kappa"]) == kappa
                and metrics["kappa_status"] == "defined", "Parent kappa differs")
    yn = table[0][1] + table[1][0]
    other = sum(table[a][b] + table[b][a] for a in (0, 1) for b in (2, 3))
    na_ca = table[2][3] + table[3][2]
    require(integer(metrics["yes_no_pairs"]) == yn
            and integer(metrics["assessed_vs_other_pairs"]) == other
            and integer(metrics["not_applicable_vs_cannot_assess_pairs"]) == na_ca
            and same + yn + other + na_ca == pairs, "Pair partitions differ")
    categories = metrics["subject_categories"]
    expected = {"stable_" + s for s in STATES} | {
        "changing_with_yes_and_no", "changing_without_yes_and_no"}
    require(set(categories) == expected, "Subject-category keys differ")
    require(sum(integer(v) for v in categories.values()) == n, "Subject partition differs")
    stable = sum(categories["stable_" + s] for s in STATES)
    require(integer(metrics["all_five_equal_subjects"]) == stable
            and fraction(metrics["all_five_equal_fraction"]) == Fraction(stable, n),
            "Stable-subject relation differs")
    retention = {s: Fraction(2 * table[i][i], endpoint[s]) if endpoint[s] else None
                 for i, s in enumerate(STATES)}
    require(po == sum((prevalence[s] * retention[s] for s in STATES
                       if retention[s] is not None), Fraction(0)),
            "Observed retention identity failed")
    return {"subjects": n, "raw_labels": labels, "derived_repeat_pairs": pairs,
            "observed_agreement": po, "parent_marginal_chance_agreement": pe,
            "parent_kappa": kappa, "prevalence": prevalence,
            "symmetric_endpoint_counts": endpoint, "state_retention": retention}


def decompose(original, later):
    delta = later["observed_agreement"] - original["observed_agreement"]
    absent = [s for s in STATES if original["state_retention"][s] is None
              or later["state_retention"][s] is None]
    if absent:
        return {"orientation": "later_minus_original", "observed_difference": delta,
                "status": "undefined_state_conditional_retention", "absent_states": absent,
                "composition_total": None, "retention_total": None, "by_state": None}
    rows = []
    for s in STATES:
        po, pl = original["prevalence"][s], later["prevalence"][s]
        ro, rl = original["state_retention"][s], later["state_retention"][s]
        rows.append({"state": s, "composition": (pl - po) * (rl + ro) / 2,
                     "retention": (rl - ro) * (pl + po) / 2})
    composition = sum((r["composition"] for r in rows), Fraction(0))
    retention = sum((r["retention"] for r in rows), Fraction(0))
    require(composition + retention == delta, "Exact decomposition identity failed")
    return {"orientation": "later_minus_original", "observed_difference": delta,
            "status": "defined", "absent_states": [], "composition_total": composition,
            "retention_total": retention, "by_state": rows}


def analyze_public(result, profile, execution, protocol):
    """No path dereferences; receives only the four pinned public objects."""
    require(result["policy"] == profile["policy"] == "historical_four_state_repeat_agreement_v1",
            "Parent policy differs")
    require(result["states"] == profile["states"] == list(STATES), "State order differs")
    require(result["planned"] == profile["planned"] == execution["terminal"]["geometry"],
            "Parent geometry bindings differ")
    require(result["cohort_commitments"] == profile["cohorts"]
            and result["evidence_pins"] == profile["evidence_pins"], "Parent commitments differ")
    require(result["available_runs"] == 55 and result["missing_runs"] == 0
            and execution["analysis_executions"] == 1 and execution["terminal"]["exit_code"] == 0
            and execution["terminal"]["source_pins_unchanged"] is True,
            "Completed-parent evidence differs")
    for parent in (result, execution):
        require(parent["provider_calls"] == 0 and parent["human_targets_materialized"] is False
                and parent["native_admission_replayed"] is False, "Parent evidence scope differs")
    require(result["interendpoint_measured"] is False and result["promotion"] is False,
            "Parent interpretation scope differs")
    require([r["cohort"] for r in result["rows"]] == list(COHORTS), "Cohort order differs")
    summaries = []
    for row, expected_items, expected_prompts in zip(result["rows"], (6, 5), (6, 4)):
        require(row["items"] == expected_items and row["prompt_groups"] == expected_prompts
                and row["repetitions"] == 5 and row["question_positions_per_item"] == 179,
                "Fixed cohort geometry differs")
        require(profile["cohorts"][row["cohort"]]["items"] == expected_items
                and profile["cohorts"][row["cohort"]]["prompt_groups"] == expected_prompts,
                "Profile cohort geometry differs")
        per = row["per_item"]
        require([m["ordinal"] for m in per] == list(range(1, expected_items + 1)),
                "Opaque per-item membership differs")
        detail = [{"ordinal": m["ordinal"], **describe(m)} for m in per]
        require(all(m["subjects"] == 179 for m in detail), "Per-item subject count differs")
        total = describe(row["metrics"])
        require(total["subjects"] == expected_items * 179, "Cohort subject count differs")
        for i in range(4):
            for j in range(4):
                require(sum(m["label_cross_tab"][i][j] for m in per)
                        == row["metrics"]["label_cross_tab"][i][j], "Item table sum differs")
        for s in STATES:
            require(sum(m["state_counts"][s] for m in per)
                    == row["metrics"]["state_counts"][s], "Item state-count sum differs")
        require(sum((m["observed_agreement"] for m in detail), Fraction(0)) / expected_items
                == total["observed_agreement"], "Equal-item observed agreement differs")
        summaries.append({"cohort": row["cohort"], "items": expected_items,
                          "prompt_groups": expected_prompts, "cohort_summary": total,
                          "per_item_context_only": detail})
    planned = result["planned"]
    for key, actual in [
        ("items", sum(r["items"] for r in summaries)),
        ("item_question_subjects", sum(r["cohort_summary"]["subjects"] for r in summaries)),
        ("raw_labels", sum(r["cohort_summary"]["raw_labels"] for r in summaries)),
        ("repeat_index_pair_comparisons",
         sum(r["cohort_summary"]["derived_repeat_pairs"] for r in summaries))]:
        require(planned[key] == actual, "Whole-panel geometry differs")
    comparison = decompose(*(r["cohort_summary"] for r in summaries))
    return {"schema": "cwr_public_state_retention_decomposition_report_v1",
            "policy": protocol["policy"], "rows": summaries, "comparison": comparison,
            "planned_parent_geometry": planned, "denominator_note": protocol["interpretation"]["dependence"],
            "interpretation": protocol["interpretation"], "refitting": False,
            "provider_calls": 0, "human_targets_opened": False, "native_admission_replayed": False,
            "historical_source_executed": False, "promotion": False}


def create(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    require(path.read_bytes() == raw, "Output readback differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    stage = Path(__file__).absolute().parent
    plain(stage, directory=True)
    implementation_path = stage / "analyze.py"
    protocol_path = stage / "protocol.json"
    plain(implementation_path)
    plain(protocol_path)
    implementation = implementation_path.read_bytes()
    protocol_raw = protocol_path.read_bytes()
    require(sha(protocol_raw) == PROTOCOL_SHA, "Frozen protocol changed")
    protocol = parse(protocol_raw)
    package = args.public_package
    plain(package, directory=True)
    require(args.output.is_absolute() and args.output.parent == stage
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", args.output.name) is not None
            and not args.output.exists(), "Fresh direct child of owned stage required")
    require(not stage.is_relative_to(package) and not package.is_relative_to(stage),
            "Public package and private stage must be disjoint")
    captured = {}
    for name, pin in protocol["inputs"].items():
        path = package / name
        plain(path)
        raw = path.read_bytes()
        require(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"],
                "Exact public input pin differs: " + name)
        captured[name] = raw
    result, profile, execution = (parse(captured[n]) for n in
                                  ("result.json", "profile.json", "execution.json"))
    require(result["profile_sha256"] == sha(captured["profile.json"])
            and result["source_sha256"] == sha(captured["source.py"])
            and execution["terminal"]["report_sha256"] == sha(captured["result.json"]),
            "Public source/profile/completion binding differs")
    report = analyze_public(result, profile, execution, protocol)
    report["input_commitments"] = protocol["inputs"]
    report["protocol_sha256"] = PROTOCOL_SHA
    report["implementation_sha256"] = sha(implementation)
    for name, raw in captured.items():
        require((package / name).read_bytes() == raw, "Public input changed before output")
    require(implementation_path.read_bytes() == implementation
            and protocol_path.read_bytes() == protocol_raw, "Implementation/protocol changed")
    args.output.mkdir()
    outputs = {"report.json": canonical(report), "protocol.json": protocol_raw,
               "analyze.py": implementation}
    for name, raw in outputs.items():
        create(args.output / name, raw)
    terminal = {"schema": "cwr_public_state_retention_terminal_v1", "status": "completed",
                "files": {name: {"bytes": len(raw), "sha256": sha(raw)}
                          for name, raw in outputs.items()},
                "input_commitments": protocol["inputs"], "provider_calls": 0,
                "human_targets_opened": False, "historical_source_executed": False,
                "scope": "Public aggregate arithmetic only; no atomic input snapshot or native replay."}
    create(args.output / "terminal.json", canonical(terminal))
    print(json.dumps({"status": "completed", "report_sha256": sha(outputs["report.json"])}))


if __name__ == "__main__":
    main()
