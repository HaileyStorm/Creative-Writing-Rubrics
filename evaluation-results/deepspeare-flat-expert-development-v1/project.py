"""Project the pinned private poetry analysis to non-case-level counts."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

PRIMARY = "808a9a8679561dbaa1c9114aeafd25f5172ecea542303f61c696a452b087e4c2"
CANDIDATE = "5ffacc498d1454db86207ffd3d401405e347bdd341620d523e332aa16988cd16"


def load(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Private input differs from its saved commitment")
    return json.loads(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("primary", type=Path)
    p.add_argument("candidate", type=Path)
    args = p.parse_args()
    d, c = load(args.primary, PRIMARY), load(args.candidate, CANDIDATE)
    states = d["criterion_coverage"]
    ca = sum(states[x]["admitted_states"]["CANNOT_ASSESS"] for x in ("layout_or_context_wording", "other_wording"))
    planned = sum(states[x]["planned"] for x in ("layout_or_context_wording", "other_wording"))
    out = {
        "policy": "deepspeare_flat_expert_availability_aggregate_v1",
        "completed_cases": d["completed_cases"],
        "recorded_attempt_starts": d["recorded_attempt_starts"],
        "cwr_unavailable": d["case_dispositions"]["cwr"]["unavailable"],
        "cwr_provisional": d["cwr_status"]["PROVISIONAL"],
        "direct_admitted": d["case_dispositions"]["direct"]["admitted"],
        "cwr_coverage_minimum": d["cwr_weighted_coverage"]["minimum"],
        "cwr_coverage_maximum": d["cwr_weighted_coverage"]["maximum"],
        "criterion_positions": planned,
        "cannot_assess": ca,
        "candidate_projections": sum(row.get("projection_sha256") is not None for row in c["cases"]),
        "candidate_changed_threshold_positions": sum(row["changed_threshold_positions"] for row in c["cases"]),
        "readability_strict_reference_pairs": d["axes"]["readability"]["pairs"]["all"]["strict"],
        "emotion_strict_reference_pairs": d["axes"]["emotion"]["pairs"]["all"]["strict"],
        "readability_common_pairs": d["axes"]["readability"]["pairs"]["all"]["common"],
        "emotion_common_pairs": d["axes"]["emotion"]["pairs"]["all"]["common"],
    }
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
