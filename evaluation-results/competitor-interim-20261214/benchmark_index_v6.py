"""Index additional public matched comparisons without accessing private data."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCES = {
    "idest_holdout": "hbq-idest-comprehensibility-holdout-20261214/aggregate.json",
    "nextchapter": "hbq-nextchapter-coherence-20261214/summary.json",
    "nextchapter_repetition": "hbq-nextchapter-coherence-20261214/repetition-control-v1.json",
    "loop": "hbq-loop-aware-coherence-20261214/aggregate-v1.json",
    "loop_recount": "hbq-loop-aware-coherence-20261214/recount-v1.json",
    "loop_controls": "hbq-loop-aware-coherence-20261214/controls-v1.json",
    "poetry_vividness": "hbq-poetry-vividness-pilot-20261214/aggregate.json",
}

def read(root, relative):
    data = (root / relative).read_bytes()
    return {"source": relative, "sha256": hashlib.sha256(data).hexdigest(),
            "values": json.loads(data)}

def exact(x):
    return {"exact": str(x), "decimal": float(x)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation-root", type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    prior = json.loads(subprocess.run(
        [sys.executable, str(root / "competitor-interim-20261214/benchmark_index_v5.py"),
         "--evaluation-root", str(root)], check=True, capture_output=True).stdout)
    if prior["schema"] != "cwr_selected_competitor_index_v5":
        raise ValueError("Unexpected preceding index")
    src = {name: read(root, path) for name, path in SOURCES.items()}

    data = src["idest_holdout"]["values"]
    if (data["planned_cases"], data["common_cases_with_reference"],
        data["planned_within_language_pairs"], data["strict_reference_pairs"],
        data["reference_ties"], data["pairs_missing_prediction"]) != (72,70,396,368,6,22):
        raise ValueError("IDEST population changed")
    groups = data["per_language"]
    methods = ("canonical", "confidence_projection", "direct", "inverse_words")
    if len(groups) != 6:
        raise ValueError("Unexpected language count")
    scores = {}
    for method in methods:
        contributions = []
        for group in groups.values():
            n = group["strict_reference_pairs"]
            c = group["methods"][method]
            if c["match"] + c["tie"] + c["opposite"] != n:
                raise ValueError("IDEST pair partition differs")
            contributions.append(Fraction(2 * c["match"] + c["tie"], 2 * n))
        score = sum(contributions, Fraction()) / len(contributions)
        if score != Fraction(data["equal_language_credit_exact"][method]):
            raise ValueError("IDEST weighted credit differs")
        scores[method] = exact(score)
    idest = {"planned_cases":72, "cases":70, "planned_pairs":396, "strict_pairs":368,
             "reference_ties":6, "pairs_missing_prediction":22, "language_groups":6,
             "equal_language_credit":scores, "pooled_pair_counts":data["pooled_pair_counts"],
             "score_occupancy":data["score_occupancy"], "bootstrap":data["bootstrap"],
             "original_join_established":data["original_join_established"]}

    nc = src["nextchapter"]["values"]
    if (nc["cases_completed"], nc["model_attempts_planned"],
        nc["native_receipts_replayed"]) != (96,192,192):
        raise ValueError("Next Chapter coverage differs")
    nc_rows = {}
    for name, p in nc["populations"].items():
        n = p["strict_pairs"]
        for method, c in p["methods"].items():
            if c["correct"] + c["model_tie"] + c["reversal"] != n:
                raise ValueError("Next Chapter pair partition differs")
        if p["shared_pairs_including_human_ties"] - p["human_ties"] != n:
            raise ValueError("Next Chapter reference partition differs")
        nc_rows[name] = {k:p[k] for k in ("population_role","planned_cases","common_cases",
            "planned_contexts","evaluable_contexts","possible_pairs_before_exclusions",
            "shared_pairs_including_human_ties","human_ties","strict_pairs","methods",
            "candidate_minus","score_distributions_all_available_cases")}
        nc_rows[name]["passes_pre_set_practical_screen"] = p.get("passes_pre_set_practical_screen")
    repetition = src["nextchapter_repetition"]["values"]

    loop = src["loop"]["values"]
    recount = src["loop_recount"]["values"]
    controls = src["loop_controls"]["values"]
    loop_rows = {}
    for name, p in loop["populations"].items():
        r = recount["populations"][name]
        c = controls["populations"][name]
        if (p["common_cases"],p["evaluable_contexts"],p["counts"]["strict_pairs"]) != (
            r["common_cases"], r["direct_comparison"]["evaluable_contexts"],
            c["counts"]["strict_pairs"]):
            raise ValueError("Loop comparison denominator differs")
        for method in ("baseline","new"):
            if abs(p["equal_context_credit"][method] -
                   r["direct_comparison"]["equal_context_credit"][method]) > 1e-12:
                raise ValueError("Loop recount differs")
        counts = r["canonical_subset_comparison"]["counts"]
        n = counts["strict_pairs"]
        for method in ("baseline","new","canonical"):
            if sum(counts.get(method + "_" + suffix,0) for suffix in ("correct","tie","wrong")) != n:
                raise ValueError("Loop pair partition differs")
        loop_rows[name] = {"planned_cases":p["planned_cases"],"cases":p["common_cases"],
             "planned_pairs":p["planned_pairs"],"strict_pairs":n,
             "evaluable_contexts":p["evaluable_contexts"],
             "equal_context_credit":r["canonical_subset_comparison"]["equal_context_credit"],
             "pair_counts":counts,"direct_endpoints":r["matched_1_to_5_endpoints"],
             "controls":c,"candidate_minus_baseline":p["new_minus_baseline"]}

    poetry = src["poetry_vividness"]["values"]
    if (poetry["common_new_arm_scored_poems"], poetry["strict_reference_pairs"]) != (11,55):
        raise ValueError("Poetry scope differs")
    pc = {}
    for name, c in poetry["methods"].items():
        if c["correct"] + c["ties"] + c["reversed"] != 55 or c["missing_pairs"] != 0:
            raise ValueError("Poetry pair partition differs")
        pc[name] = {"credit":exact(Fraction(2*c["correct"]+c["ties"],110)), "counts":c}
    rows = {"idest_within_source_holdout":idest,
            "nextchapter_released_scalar":{"populations":nc_rows,
                "repetition_control":repetition},
            "nextchapter_loop_development":{"populations":loop_rows},
            "poetry_vividness_development":{"cases":11,"pairs":55,"methods":pc,
                "new_arm_ratings":poetry["new_arm_ratings"]}}
    output = {"schema":"cwr_selected_competitor_index_v6","base_index_v5":prior,
              "additional_sources":src,"recomputed_rows":rows,
              "scope":"Selected matched comparisons; not a pooled leaderboard or complete benchmark.",
              "limits":"Next Chapter equal-context credits are retained aggregate values, not reconstructed from pooled pair counts. Published source hashes bind aggregates; their original reference and receipt inputs are private. Read the linked reports for populations, exposure, missingness, dependence and join limitations."}
    sys.stdout.buffer.write((json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())

if __name__ == "__main__":
    main()
