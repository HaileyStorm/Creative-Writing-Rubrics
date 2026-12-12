"""Regenerate a selected machine-readable index from published aggregate JSON.

Run from any working directory. Output goes to stdout; no private data or
research job is read. This is a selected report index, not a complete census.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    "ttcw": "hbq-human-alignment-ttcw-expert-v1/summary.json",
    "psychdepth_primary": "hbq-psychdepth-reader-alignment-v1/public-primary-v1.json",
    "psychdepth_rank": "hbq-psychdepth-reader-alignment-v1/matched-reader-association-final.json",
    "dryad": "hbq-dryad-matched-methods-development-v1/summary.json",
    "poetry": "hbq-poetry-reader-alignment-v1/selected-aggregate.json",
    "psychdepth_calibration": "hbq-psychdepth-full-cwr-calibration-v1/summary.json",
    "hanna_calibration": "hbq-hanna-group-heldout-calibration-v1/summary.json",
}


def main():
    docs, provenance = {}, {}
    for name, relative in SOURCES.items():
        raw = (ROOT / relative).read_bytes()
        docs[name] = json.loads(raw)
        provenance[name] = {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}
    t, p, rank = docs["ttcw"], docs["psychdepth_primary"], docs["psychdepth_rank"]
    d, pc, hc = docs["dryad"], docs["psychdepth_calibration"], docs["hanna_calibration"]
    result = {
        "schema": "cwr_selected_public_evidence_index_v1",
        "scope": "Selected already-published aggregates; not a complete artifact, request or leaf census.",
        "sources": provenance,
        "ttcw": {
            "stories": t["cohort"]["ai_stories"], "plot_groups": t["cohort"]["plot_groups"],
            "criteria_per_story": t["cohort"]["tests_per_story"],
            "historical_endpoint_comparisons": {name: t["frozen_comparison"][name] for name in ("sol", "grok")},
            "limitation": "Historical endpoint arms and one exposed expert panel; not independent confirmation.",
        },
        "psychdepth": {
            "planned": p["denominators"], "slot_counts": p["slot_counts"],
            "equal_premise_pds_minus_cwr": p["conditional_equal_premise_pds_minus_cwr"],
            "missing_outcome_bounds": [p["missing_data_completion_lower"], p["missing_data_completion_upper"]],
            "rank_matched_stories": rank["matched_stories"],
            "pooled_rank_vs_reader_mean": rank["spearman_vs_five_reader_mean"],
            "limitation": p["limitations"],
        },
        "poetry": docs["poetry"],
        "dryad": {
            "three_way_stories": d["three_way_stories"], "three_way_pairs": d["three_way_pairs"],
            "three_way": d["three_way"], "four_way_stories": d["four_way_stories"],
            "four_way_pairs": d["four_way_pairs"], "four_way": d["four_way"],
            "limitation": "Selected overlapping subsets; historical Grok reconstruction is provisional.",
        },
        "calibration": {
            "psychdepth": {"stories": pc["stories"], "groups": pc["premises"], "equal_group_mae": pc["equal_premise_mae"], "limitations": pc["limitations"]},
            "hanna": {"stories": hc["stories"], "groups": hc["groups"], "equal_group_mae": hc["mean_group_mae"], "limitations": hc["limitations"]},
        },
        "excluded_from_machine_projection": ["Additional published and private studies are not enumerated."],
        "interpretation": "Metrics and cohorts differ and overlap. Missing fields are unreported, not zero; this index establishes no candidate promotion or release.",
    }
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
