"""Compare published imagery/vividness ordering credits across six reader panels."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path


POLICY = "cwr_poetry_imagery_cross_dataset_v1"
LEAVES = {"compression", "diction", "figurative", "image_concrete", "image_relation", "no_cliche"}
PINS = {
    "hbq-poetry-sensory-reader-20261216/confidence-sensitivity.json": "e58e555e09ab4db9c8c249d5d636f0ee7cf265086d60b976538d9b69448a63bf",
    "hbq-poetry-sensory-reader-20261216/earlier-confidence.json": "8eaf287e78bda498ecf99b3c56aa38bb1ccfbde77d11d5fe438bccca7ded8651",
    "hbq-poetry-imagery-expansion-20261221/confidence-secondary.json": "789182f5f8bba1b44095a026791957416a0b4b35744b00fb0e4c8650f5abde44",
    "hbq-poetry-imagery-matched-20261215/confidence-posthoc-v1.json": "e8cbffe2456facf494d4020ffad2e88992ce6c56636818d0e7c03054f794fcfd",
    "hbq-chaudhuri-poetry-vividness-20261215/analysis-v1.json": "537627421e6aa26486fed04521e1154b35037612bcabd89f807bf2ea0a4ef6ed",
    "hbq-chaudhuri-poetry-vividness-20261215/criterion-diagnostic-v1.json": "e58d7767ffc012e31faad93f268427b3730f6605ba1e081879756d996245ba11",
    "hbq-porter-machery-poetry-imagery-20261216/analysis-v1.json": "aea46e3934162f760ade7a397d0d0c37e9329dc72f166ff3bbcfa4a68aabbfa0",
    "hbq-french-poetry-imagination-20261215/aggregate.json": "4f02950cc61943d4244def255d53b48e968cef4ffe3b53e2fb14921e2879e6c1",
    "hbq-french-poetry-imagination-20261215/criterion-diagnostic-v1.json": "d650f1411e98cae6549f71811d63359619e05d89b713eaf12e79be8b700bbbdd",
    "hbq-poetry-imagery-presence-vividness-20261221/aggregate.json": "c1b50b212ab8b6eb041ddf562fd5e278ee4f4a6e331ab819e8ba8b9cd154d03a",
}
PANEL_ORDER = (
    "on006648_sensory_27",
    "on006648_expansion_28",
    "on006648_earlier_26_all_pairs",
    "chaudhuri_25",
    "porter_machery_10",
    "french_19",
)
COMPARISONS = (
    ("direct_vs_canonical", "direct", "canonical"),
    ("direct_vs_words", "direct", "words"),
    ("confidence_vs_canonical", "confidence", "canonical"),
    ("confidence_vs_direct", "confidence", "direct"),
    ("confidence_vs_words", "confidence", "words"),
)


def digest(raw):
    return sha256(raw).hexdigest()


def load(root, relative):
    raw = (root / relative).read_bytes()
    if digest(raw) != PINS[relative]:
        raise ValueError("Changed source: " + relative)
    return json.loads(raw)


def method(agree, tie, oppose, strict, published=None, label=""):
    if min(agree, tie, oppose) < 0 or agree + tie + oppose != strict:
        raise ValueError("Pair accounting differs: " + label)
    expected = Fraction(2 * agree + tie, 2 * strict)
    if published is not None and not math.isclose(
        float(expected), published, rel_tol=0, abs_tol=1e-12
    ):
        raise ValueError("Published credit differs: " + label)
    return {
        "agree": agree,
        "tie": tie,
        "oppose": oppose,
        "ordering_credit": float(expected),
    }


def states(dispositions, cases, label):
    if set(dispositions) != LEAVES:
        raise ValueError("Leaf inventory differs: " + label)
    result = {}
    for leaf in sorted(dispositions):
        counts = {str(key): int(value) for key, value in sorted(dispositions[leaf].items())}
        if sum(counts.values()) != cases or any(value < 0 for value in counts.values()):
            raise ValueError("Leaf dispositions do not sum to cases: " + label + "/" + leaf)
        result[leaf] = counts
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.evaluation_root.resolve()
    own = load(root, "hbq-poetry-imagery-presence-vividness-20261221/aggregate.json")

    panels = {}

    s27 = load(root, "hbq-poetry-sensory-reader-20261216/confidence-sensitivity.json")
    if (s27.get("cases"), s27.get("reader_mean_ties")) != (27, 0):
        raise ValueError("sensory_27 coverage differs")
    strict = 27 * 26 // 2
    panels["on006648_sensory_27"] = {
        "cases": 27,
        "strict_pairs": strict,
        "reader_ties": 0,
        "language": "English",
        "reader_focus": "imagery",
        "methods": {
            name: method(row["agree"], row["tie"], row["oppose"], strict, row["credit"], "sensory_27/" + name)
            for name, row in s27["methods"].items()
        },
        "criterion_states": states(
            {key.split(".")[-1]: value for key, value in own["panels"]["sensory_27"]["leaf_dispositions"].items()},
            27,
            "sensory_27",
        ),
    }
    if set(panels["on006648_sensory_27"]["methods"]) != {"canonical", "confidence", "direct", "words"}:
        raise ValueError("sensory_27 method inventory differs")

    s28 = load(root, "hbq-poetry-imagery-expansion-20261221/confidence-secondary.json")
    if (s28.get("common_poems"), s28.get("strict_pairs"), s28.get("reader_ties")) != (28, 377, 1):
        raise ValueError("expansion_28 coverage differs")
    panels["on006648_expansion_28"] = {
        "cases": 28,
        "strict_pairs": 377,
        "reader_ties": 1,
        "language": "English",
        "reader_focus": "imagery",
        "methods": {
            name: method(row["agree"], row["tie"], row["oppose"], 377, row["credit"], "expansion_28/" + name)
            for name, row in s28["methods"].items()
        },
        "criterion_states": states(
            {key.split(".")[-1]: value for key, value in own["panels"]["expansion_28"]["leaf_dispositions"].items()},
            28,
            "expansion_28",
        ),
    }
    if set(panels["on006648_expansion_28"]["methods"]) != {"canonical", "confidence", "direct", "words"}:
        raise ValueError("expansion_28 method inventory differs")

    earlier = load(root, "hbq-poetry-sensory-reader-20261216/earlier-confidence.json")
    if (
        earlier.get("cases"),
        earlier.get("strict_pairs"),
        earlier.get("reader_ties"),
        earlier.get("planned_pairs"),
    ) != (26, 324, 1, 325):
        raise ValueError("earlier_26 coverage differs")
    earlier_methods = {}
    for source_name, name in (("canonical", "canonical"), ("direct", "direct"), ("projection", "confidence")):
        row = earlier["methods"][source_name]
        earlier_methods[name] = method(
            row["agree"], row["tie"], row["oppose"], 324, row["credit"], "earlier_26/" + name
        )
    matched = load(root, "hbq-poetry-imagery-matched-20261215/confidence-posthoc-v1.json")
    if matched.get("strict_pairs") != 12:
        raise ValueError("matched subset size differs")
    matched_methods = {}
    for source_name, name in (("canonical", "canonical"), ("direct", "direct"), ("projection", "confidence")):
        exact = Fraction(matched["mean_credit"][source_name]["exact"])
        if not math.isclose(
            float(exact), matched["mean_credit"][source_name]["decimal"], rel_tol=0, abs_tol=1e-12
        ):
            raise ValueError("Matched exact credit differs: " + name)
        counts = matched["counts"]
        prefix = {"canonical": "canonical", "direct": "direct", "projection": "projection"}[source_name]
        agree = counts[prefix + "_correct"]
        tie = counts[prefix + "_tie"]
        oppose = 12 - agree - tie
        summary = method(agree, tie, oppose, 12, float(exact), "matched_12/" + name)
        matched_methods[name] = summary
    panels["on006648_earlier_26_all_pairs"] = {
        "cases": 26,
        "strict_pairs": 324,
        "reader_ties": 1,
        "language": "English",
        "reader_focus": "imagery",
        "methods": earlier_methods,
        "original_matched_subset_12": matched_methods,
    }

    ch = load(root, "hbq-chaudhuri-poetry-vividness-20261215/analysis-v1.json")
    cd = load(root, "hbq-chaudhuri-poetry-vividness-20261215/criterion-diagnostic-v1.json")
    if ch.get("matched_poems") != 25:
        raise ValueError("Chaudhuri cases differ")
    ch_methods = {}
    for name in ("canonical", "direct", "words"):
        row = ch["methods_common_pairs"][name]
        if (row["strict_pairs"], row["reference_ties"]) != (299, 1):
            raise ValueError("Chaudhuri coverage differs: " + name)
        ch_methods[name] = method(
            row["agree"], row["ties"], row["opposite"], 299, row["credit"], "chaudhuri/" + name
        )
    confidence = cd["all_cases"]["confidence"]
    if confidence["strict_pairs"] != 299:
        raise ValueError("Chaudhuri confidence coverage differs")
    ch_methods["confidence"] = method(
        confidence["agree"],
        confidence["ties"],
        confidence["opposite"],
        299,
        confidence["credit"],
        "chaudhuri/confidence",
    )
    for name in ("canonical", "direct"):
        primary = ch["methods_common_pairs"][name]
        secondary = cd["all_cases"][name]
        if (
            primary["agree"],
            primary["ties"],
            primary["opposite"],
            primary["credit"],
        ) != (secondary["agree"], secondary["ties"], secondary["opposite"], secondary["credit"]):
            raise ValueError("Chaudhuri sources disagree: " + name)
    panels["chaudhuri_25"] = {
        "cases": 25,
        "strict_pairs": 299,
        "reader_ties": 1,
        "language": "English",
        "reader_focus": "vividness",
        "methods": ch_methods,
        "criterion_states": states(cd["criterion_states"], 25, "chaudhuri"),
    }

    pm = load(root, "hbq-porter-machery-poetry-imagery-20261216/analysis-v1.json")
    if pm.get("matched_poems") != 10:
        raise ValueError("Porter-Machery cases differ")
    pm_methods = {}
    for source_name, name in (("cwr", "canonical"), ("direct", "direct"), ("words", "words")):
        row = pm["methods_common_pairs"][source_name]
        if (row["strict_pairs"], row["reference_ties"]) != (45, 0):
            raise ValueError("Porter-Machery coverage differs: " + name)
        pm_methods[name] = method(
            row["agree"], row["tie"], row["oppose"], 45, row["credit"], "porter_machery/" + name
        )
    panels["porter_machery_10"] = {
        "cases": 10,
        "strict_pairs": 45,
        "reader_ties": 0,
        "language": "English",
        "reader_focus": "imagery",
        "methods": pm_methods,
    }

    fr = load(root, "hbq-french-poetry-imagination-20261215/aggregate.json")
    fd = load(root, "hbq-french-poetry-imagination-20261215/criterion-diagnostic-v1.json")
    if fr.get("matched_reader_means") != 19:
        raise ValueError("French cases differ")
    fr_methods = {}
    for source_name, name in (
        ("canonical", "canonical"),
        ("direct", "direct"),
        ("projection", "confidence"),
        ("words", "words"),
    ):
        row = fr["methods"][source_name]
        if (row["strict_pairs"], row["human_ties"]) != (162, 9):
            raise ValueError("French coverage differs: " + name)
        fr_methods[name] = method(
            row["correct"], row["ties"], row["opposite"], 162, row["pair_accuracy"], "french/" + name
        )
    panels["french_19"] = {
        "cases": 19,
        "strict_pairs": 162,
        "reader_ties": 9,
        "language": "French",
        "reader_focus": "imagination",
        "methods": fr_methods,
        "criterion_states": states(fd["criterion_states"], 19, "french"),
    }

    comparisons = {}
    for name, left, right in COMPARISONS:
        higher, lower, equal, differences = [], [], [], {}
        for panel_name in PANEL_ORDER:
            methods = panels[panel_name]["methods"]
            if left not in methods or right not in methods:
                continue
            difference = methods[left]["ordering_credit"] - methods[right]["ordering_credit"]
            differences[panel_name] = round(difference, 6)
            if difference > 1e-12:
                higher.append(panel_name)
            elif difference < -1e-12:
                lower.append(panel_name)
            else:
                equal.append(panel_name)
        comparisons[name] = {
            "higher": higher,
            "lower": lower,
            "equal": equal,
            "differences": differences,
        }

    result = {
        "schema": POLICY,
        "analyzer_sha256": digest(Path(__file__).read_bytes()),
        "sources": PINS,
        "panel_order": list(PANEL_ORDER),
        "panels": panels,
        "comparisons": comparisons,
        "scope": "Cross-dataset descriptive synthesis of published aggregate ordering credits from six reader-reference panels; no private records, native calls or new judgments.",
        "limits": [
            "Panels differ in source, construct, language, scale, prior exposure and analysis timing; the French imagination panel is not an English imagery replication.",
            "Credits are descriptive ordering statistics on dependent pairs with shared readers and poems; no pooled significance test or overall winner is claimed.",
            "The earlier 26-poem all-pairs view was post hoc; its original 12-pair matched subset is reported separately.",
            "Means and intervals for panel-level uncertainty remain in each original report; this synthesis verifies published arithmetic only.",
        ],
    }
    payload = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as handle:
        handle.write(payload)
    print("aggregate_sha256", digest(payload))
    print("panels", len(panels))


if __name__ == "__main__":
    main()
