"""Count participant-identifier reuse without reading prose or preference values."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from selection_exposure import checked, require

SUMMARY = "cc70c551bd41c7adb3f3a65fe4faae25073a1d59bb1bb2f8ae6148ca0ef852fa"
PANELS = ("expert", "lay")


def inventory(rows, reference):
    # Compare rater identifiers within panel only. A hash is not a verified person.
    writers = {r["writer_hash"] for r in reference}
    pair_ids = {r["pair_id"] for r in rows}
    targets = {r["target_hash"] for r in rows}
    panels = {}
    eligible = []
    intact = []
    for panel in PANELS:
        old = {r["rater_hash"] for r in reference if r["panel"] == panel}
        group = [r for r in rows if r["panel"] == panel]
        raters = {r["rater_hash"] for r in group}
        require(None not in old | raters, "Missing rater identity")
        identities = {(r["pair_id"], r["rater_hash"]) for r in group}
        counts = Counter(pair for pair, rater in identities)
        remaining = [r for r in group if r["rater_hash"] not in old]
        fresh = Counter(pair for pair, rater in identities if rater not in old)
        eligible.append({k for k, n in counts.items() if fresh[k]*2 > n})
        intact.append({k for k, n in counts.items() if fresh[k] == n})
        panels[panel] = {
            "reference_ids": len(old), "remaining_pool_ids": len(raters),
            "shared_ids": len(old & raters), "slots": len(group),
            "distinct_pair_raters": len(identities),
            "slots_with_shared_ids": len(group)-len(remaining),
            "pairs_with_panel": len(counts),
            "pairs_with_no_shared_ids": len(intact[-1]),
            "pairs_with_disjoint_id_majority": len(eligible[-1]),
            "pairs_with_any_disjoint_slot": len(fresh),
            "targets_with_any_disjoint_slot": len({r["target_hash"] for r in remaining}),
        }
    both = set.intersection(*eligible)
    different_writer = pair_ids - {r["pair_id"] for r in rows if r["writer_hash"] in writers}
    return {
        "panels": panels,
        "pairs_with_both_panels_intact_and_disjoint": len(set.intersection(*intact)),
        "such_pairs_without_shared_writer": len(both & different_writer),
        "pairs_with_disjoint_id_majority_both_panels": len(both),
        "targets_with_such_a_pair": len({r["target_hash"] for r in rows if r["pair_id"] in both}),
        "writer_ids": len({r["writer_hash"] for r in rows}),
        "shared_writer_ids": len({r["writer_hash"] for r in rows} & writers),
        "pairs_without_shared_writer": len(different_writer),
        "targets_without_shared_writer": len(targets - {r["target_hash"] for r in rows if r["writer_hash"] in writers}),
    }


def main(root, predictions, exclusions, out):
    summary = json.loads(checked(Path(__file__).with_name("selection-exposure.json"), SUMMARY))
    pins = summary["input_sha256"]
    selection = json.loads(checked(root/"conditional-benchmark-frozen-001/selection.json", pins["selection"]))
    pred = json.loads(checked(predictions, pins["predictions"]))
    excluded = set(json.loads(checked(exclusions, summary["exclusion_input_sha256"]))["target_hashes"])
    metadata = json.loads(checked(root.parent/"mfa-sealed-metadata/full-reference-run-002/private-metadata.json",
                                  pins["private_metadata_file_sha256"]))
    by_text = {tuple("mfa-"+h for h in p["excerpt_hashes"]):p for p in selection["pairs"]}
    selected = {by_text[tuple(ids)]["pair_id"] for ids in pred["pairs"]}
    opened = [r for r in selection["planned_ballots"] if r["pair_id"] in selected]
    require(len(selected) == 8 and Counter(r["panel"] for r in opened) == summary["matched_binary_ballots"]
            and all(r["target_hash"] in excluded for r in opened), "Opened sample differs")
    pool = [r for r in selection["planned_ballots"] if r["target_hash"] not in excluded]
    limit = summary["original_confirmation_after_exclusions_upper_bounds"]
    require(len({r["target_hash"] for r in pool}) == limit["targets"]
            and len({r["pair_id"] for r in pool}) == limit["quality_pairs"]
            and Counter(r["panel"] for r in pool) == limit["planned_ballot_slots"], "Pool differs")
    grouped = defaultdict(set)
    for r in pool:
        grouped[r["pair_id"], r["panel"], r["rater_hash"]].add(
            (r["judgment_identity_hash"], r["ordered_pair_hash"]))
    require(all(len(v) == 1 for v in grouped.values()), "Repeated ID with different judgment or order")
    conservative = [r for r in metadata["rows"] if r["target_hash"] in excluded
                    and r["release"] == "author-style" and r["task"] == "quality"]
    result = dict(selection_exposure_sha256=SUMMARY, certified_unused=0,
                  known_selected=inventory(pool, opened),
                  all_excluded_quality=inventory(pool, conservative))
    with out.open("x", encoding="utf8", newline="\n") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
