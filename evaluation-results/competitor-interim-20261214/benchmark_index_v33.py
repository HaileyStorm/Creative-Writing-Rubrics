"""Add the 2026-12-21 poetry imagery and Cardillo sentence-ablation aggregates."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PINS = {
    "previous": "ad8620937c387db01b1c3c8da3b6b34d650c355914adba84885f4f284cbad7c1",
    "imagery": "0d404c722c1f21fa2b92ef762d9085986419f9150d3a9c75a1e63744d4353ca1",
    "confidence": "789182f5f8bba1b44095a026791957416a0b4b35744b00fb0e4c8650f5abde44",
    "cardillo": "a119deac009107f2c4102d540eafbe9f43904efecbc057ee38cf0cb20260ce95",
}

# Historical v23 and v28 pinned these two files over CRLF bytes. Git normalizes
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


def check_partition(row, n, tie_key, reverse_key, label):
    counts = [row.get("agree"), row.get(tie_key), row.get(reverse_key)]
    if any(type(value) is not int or value < 0 for value in counts) or sum(counts) != n:
        raise ValueError(label + " partition differs")
    expected = (counts[0] + counts[1] / 2) / n
    check_close(row.get("credit"), expected, label + " credit")
    return expected


def check_deltas(declared, methods, label):
    expected = {
        "ablation_minus_direct": methods["ablation"]["credit"] - methods["direct"]["credit"],
        "ablation_minus_words": methods["ablation"]["credit"] - methods["words"]["credit"],
        "direct_minus_words": methods["direct"]["credit"] - methods["words"]["credit"],
    }
    if set(declared) != set(expected):
        raise ValueError(label + " contrasts differ")
    for name, value in expected.items():
        check_close(declared[name], value, label + " " + name)


def build_previous_index(root):
    previous_path = root / "competitor-interim-20261214/benchmark_index_v32.py"
    read_pinned(previous_path, PINS["previous"], "previous")
    with tempfile.TemporaryDirectory(prefix="cwr-index-v33-") as temporary:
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
        previous_shadow = shadow / "competitor-interim-20261214/benchmark_index_v32.py"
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
    if prior.get("schema") != "cwr_selected_competitor_index_v32":
        raise ValueError("Previous index differs")
    return prior


def validate_imagery(agg, confidence):
    if (
        agg.get("planned_poems"),
        agg.get("common_poems"),
        agg.get("planned_pairs"),
        agg.get("common_strict_reader_pairs"),
        agg.get("reader_ties"),
        agg.get("development_screen"),
    ) != (28, 28, 378, 377, 1, "pass"):
        raise ValueError("Imagery expansion coverage or screen differs")
    if agg["planned_poems"] * (agg["planned_poems"] - 1) // 2 != agg["planned_pairs"]:
        raise ValueError("Imagery planned pair total differs")
    if agg["common_strict_reader_pairs"] + agg["reader_ties"] != agg["planned_pairs"]:
        raise ValueError("Imagery reader pair accounting differs")
    methods = agg["methods"]
    if set(methods) != {"cwr", "direct", "words"}:
        raise ValueError("Imagery methods differ")
    for name, row in methods.items():
        check_partition(row, 377, "ties", "reverse", "Imagery " + name)
    check_close(
        agg["direct_minus"]["cwr"],
        methods["direct"]["credit"] - methods["cwr"]["credit"],
        "Imagery direct-minus-CWR",
    )
    check_close(
        agg["direct_minus"]["words"],
        methods["direct"]["credit"] - methods["words"]["credit"],
        "Imagery direct-minus-words",
    )
    for name in ("cwr", "direct"):
        scale = agg["scale"][name]
        if scale.get("available") != 28 or any(
            type(scale.get(key)) is not int or not 0 <= scale[key] <= 28
            for key in ("ceiling", "floor", "near_ceiling", "near_floor")
        ):
            raise ValueError("Imagery scale accounting differs: " + name)

    if (
        confidence.get("common_poems"),
        confidence.get("strict_pairs"),
        confidence.get("reader_ties"),
        confidence.get("secondary_screen"),
    ) != (28, 377, 1, "pass"):
        raise ValueError("Confidence sensitivity coverage or screen differs")
    secondary = confidence["methods"]
    if set(secondary) != {"canonical", "confidence", "direct", "words"}:
        raise ValueError("Confidence sensitivity methods differ")
    for name, row in secondary.items():
        check_partition(row, 377, "tie", "oppose", "Confidence " + name)
    for primary_name, secondary_name in (
        ("cwr", "canonical"),
        ("direct", "direct"),
        ("words", "words"),
    ):
        old, new = methods[primary_name], secondary[secondary_name]
        if (
            old["agree"],
            old["ties"],
            old["reverse"],
        ) != (new["agree"], new["tie"], new["oppose"]):
            raise ValueError("Confidence baseline partition differs: " + secondary_name)
        check_close(new["credit"], old["credit"], "Confidence baseline credit")
    for name in ("canonical", "direct", "words"):
        check_close(
            confidence["confidence_minus"][name],
            secondary["confidence"]["credit"] - secondary[name]["credit"],
            "Confidence-minus-" + name,
        )


def validate_cardillo(agg):
    if (
        agg.get("planned_cases"),
        agg.get("common_items"),
        agg.get("planned_pairs"),
        agg.get("common_strict_reader_pairs"),
        agg.get("human_ties_overall"),
        agg.get("coverage_fraction"),
    ) != (44, 44, 22, 940, 6, 1.0):
        raise ValueError("Cardillo coverage differs")
    if agg["common_items"] * (agg["common_items"] - 1) // 2 != (
        agg["common_strict_reader_pairs"] + agg["human_ties_overall"]
    ):
        raise ValueError("Cardillo overall pair accounting differs")
    methods = agg["methods"]
    if set(methods) != {"ablation", "direct", "words"}:
        raise ValueError("Cardillo methods differ")
    for name, row in methods.items():
        check_partition(row, 940, "ties", "reverse", "Cardillo " + name)
    check_deltas(agg["deltas"], methods, "Cardillo")

    if set(agg["within_form"]) != {"literal", "metaphor"}:
        raise ValueError("Cardillo within-form inventory differs")
    for form in ("literal", "metaphor"):
        block = agg["within_form"][form]
        n_items = block["n_items"]
        if n_items != 22:
            raise ValueError("Cardillo within-form item count differs: " + form)
        if block["human_strict_pairs"] + block["human_ties"] != n_items * (n_items - 1) // 2:
            raise ValueError("Cardillo within-form pairs differ: " + form)
        if set(block["methods"]) != set(methods):
            raise ValueError("Cardillo within-form methods differ: " + form)
        for name, row in block["methods"].items():
            check_partition(
                row, block["human_strict_pairs"], "ties", "reverse", "Cardillo " + form + " " + name
            )
        check_deltas(block["deltas"], block["methods"], "Cardillo " + form)

    cell_expected = {
        "NominalEntityAuditory|literal": (12, 65, 1),
        "NominalEntityAuditory|metaphor": (12, 65, 1),
        "NominalEntityMotion|literal": (10, 44, 1),
        "NominalEntityMotion|metaphor": (10, 45, 0),
    }
    cells = agg["within_form_modality"]
    if set(cells) != set(cell_expected):
        raise ValueError("Cardillo cell inventory differs")
    for cell, (n_items, strict, ties) in cell_expected.items():
        block = cells[cell]
        if (block.get("n_items"), block.get("human_strict_pairs"), block.get("human_ties")) != (
            n_items,
            strict,
            ties,
        ):
            raise ValueError("Cardillo cell accounting differs: " + cell)
        if strict + ties != n_items * (n_items - 1) // 2:
            raise ValueError("Cardillo cell pair total differs: " + cell)
        if set(block["methods"]) != set(methods):
            raise ValueError("Cardillo cell methods differ: " + cell)
        for name, row in block["methods"].items():
            check_partition(row, strict, "ties", "reverse", "Cardillo " + cell + " " + name)
        check_deltas(block["deltas"], block["methods"], "Cardillo " + cell)

    matched = agg["matched_pair_comparisons"]
    if (
        matched.get("planned_source_pairs"),
        matched.get("pairs_with_both_forms_common"),
        matched.get("human_strict_pairs"),
        matched.get("human_ties"),
    ) != (22, 22, 22, 0):
        raise ValueError("Cardillo matched-pair coverage differs")
    human_direction = matched["human_direction"]
    if set(human_direction) != {"literal_higher", "metaphor_higher", "tie"} or sum(
        human_direction.values()
    ) != 22:
        raise ValueError("Cardillo human direction accounting differs")
    if set(matched["model_direction"]) != set(methods):
        raise ValueError("Cardillo matched model inventory differs")
    for name, counts in matched["model_direction"].items():
        if set(counts) != {"literal_higher", "metaphor_higher", "tie"} or sum(counts.values()) != 22:
            raise ValueError("Cardillo model direction accounting differs: " + name)
    for name, row in matched["methods"].items():
        check_partition(row, 22, "ties", "reverse", "Cardillo matched " + name)
    check_deltas(matched["deltas"], matched["methods"], "Cardillo matched")

    effects = agg["screen_criteria"]["effects"]
    sample = agg["screen_criteria"]["sample"]
    overall_delta = agg["deltas"]["ablation_minus_direct"]
    literal_delta = agg["within_form"]["literal"]["deltas"]["ablation_minus_direct"]
    metaphor_delta = agg["within_form"]["metaphor"]["deltas"]["ablation_minus_direct"]
    cell_deltas = [
        cells[cell]["deltas"]["ablation_minus_direct"] for cell in cell_expected
    ]
    expected_effects = {
        "ablation_minus_direct_overall_at_least_0_05": overall_delta >= 0.05,
        "ablation_minus_direct_within_literal_nonnegative": literal_delta >= 0,
        "ablation_minus_direct_within_metaphor_nonnegative": metaphor_delta >= 0,
        "ablation_not_below_direct_in_each_form_modality_cell": all(
            value >= 0 for value in cell_deltas
        ),
    }
    expected_sample = {
        "common_items_at_least_40": agg["common_items"] >= 40,
        "each_form_modality_cell_has_at_least_one_strict_pair": all(
            cells[cell]["human_strict_pairs"] >= 1 for cell in cell_expected
        ),
        "overall_strict_pairs_at_least_100": agg["common_strict_reader_pairs"] >= 100,
        "within_literal_strict_pairs_at_least_20": agg["within_form"]["literal"][
            "human_strict_pairs"
        ]
        >= 20,
        "within_metaphor_strict_pairs_at_least_20": agg["within_form"]["metaphor"][
            "human_strict_pairs"
        ]
        >= 20,
    }
    if effects != expected_effects or set(effects) != set(expected_effects):
        raise ValueError("Cardillo effect screen differs")
    if sample != expected_sample or set(sample) != set(expected_sample):
        raise ValueError("Cardillo sample screen differs")
    expected_screen = "pass" if all(expected_effects.values()) and all(
        expected_sample.values()
    ) else "fail"
    if agg.get("development_screen") != expected_screen:
        raise ValueError("Cardillo screen disposition differs")

    bootstrap = agg["joint_bootstrap"]
    if bootstrap.get("replicates") != 10000:
        raise ValueError("Cardillo bootstrap count differs")
    for bucket, values in bootstrap["buckets"].items():
        if (
            values.get("valid_replicates", -1) + values.get("undefined_replicates", -1)
            != bootstrap["replicates"]
        ):
            raise ValueError("Cardillo bootstrap accounting differs: " + bucket)
        for contrast, interval in values["percentile_95"].items():
            if (
                len(interval) != 2
                or not all(isinstance(value, (int, float)) for value in interval)
                or interval[0] > interval[1]
            ):
                raise ValueError("Cardillo bootstrap interval differs: " + bucket + "/" + contrast)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation-root", type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    prior = build_previous_index(root)
    imagery = json.loads(
        read_pinned(
            root / "hbq-poetry-imagery-expansion-20261221/aggregate.json",
            PINS["imagery"],
            "imagery",
        )
    )
    confidence = json.loads(
        read_pinned(
            root / "hbq-poetry-imagery-expansion-20261221/confidence-secondary.json",
            PINS["confidence"],
            "confidence",
        )
    )
    cardillo = json.loads(
        read_pinned(
            root / "cardillo-sentence-imageability-ablation-20261221/aggregate.json",
            PINS["cardillo"],
            "cardillo",
        )
    )
    validate_imagery(imagery, confidence)
    validate_cardillo(cardillo)
    result = {
        "schema": "cwr_selected_competitor_index_v33",
        "base_index_v32": prior,
        "poetry_imagery_expansion": {
            "source_sha256": PINS["imagery"],
            "confidence_secondary_sha256": PINS["confidence"],
            "values": imagery,
            "confidence_secondary": confidence,
            "comparability": "Follow-up on the previously studied on006648 source and exposed reader pool; not an independent confirmation cohort.",
        },
        "cardillo_sentence_ablation": {
            "source_sha256": PINS["cardillo"],
            "values": cardillo,
            "comparability": "Published group-level sentence means across 22 selected literal/metaphor source pairs; rater count and sharing are unknown.",
        },
        "legacy_pin_compatibility": {
            "mode": "isolated CRLF-compatible copy for unchanged historical v23 and v28 pins",
            "sources": [
                {"path": relative, **pins} for relative, pins in LEGACY_CRLF.items()
            ],
        },
        "scope": "Selected source-bound comparisons; the poetry follow-up shares its source and reader pool with earlier rows, and the Cardillo study is a sentence-level development diagnostic.",
        "limits": "Checks published aggregate geometry, arithmetic and screen flags only, not private inputs, native provider calls, rater identity or independent confirmation. No canonical score or default changes follow.",
    }
    sys.stdout.buffer.write(
        (
            json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
            + "\n"
        ).encode()
    )


if __name__ == "__main__":
    main()
