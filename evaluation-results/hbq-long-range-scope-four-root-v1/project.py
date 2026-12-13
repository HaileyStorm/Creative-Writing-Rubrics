"""Project the retained, source-bound scope analysis to public aggregate counts."""
import hashlib
import json
import sys
from pathlib import Path

EXPECTED = "3077cc881a96a7015735b0dfee7a6d0266ced27095db7d188cb310aee3622cc5"

def project(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("Retained analysis bytes differ")
    source = json.loads(raw)
    slots = source["slots"]
    if (source["decision"] != "inconclusive" or source["verified_admitted_slots"] != 12
            or source["planned_roots"] != 4 or len(slots) != 12
            or any(row["state"] != "saved_admitted" for row in slots)):
        raise ValueError("Unexpected saved study disposition")
    standalone = [s for s in slots if s["scope_token"] == "story"]
    manuscript = [s for s in slots if s["scope_token"] == "manuscript"]
    baselines = [s for s in standalone if s["view"] == "baseline"]
    treatment = [s for s in standalone if s["view"] == "scope_treatment"]
    roots = {r["root_id"]: r for r in source["roots"]}
    if len(baselines) != 4 or len(treatment) != 4 or len(manuscript) != 4:
        raise ValueError("Unexpected comparison geometry")
    return {
        "planned_roots": source["planned_roots"],
        "planned_slots": source["planned_slots"],
        "saved_admitted_slots": source["verified_admitted_slots"],
        "decision": source["decision"],
        "standalone_baseline_target_not_applicable": sum(s["target"] == "NOT_APPLICABLE" for s in baselines),
        "standalone_treatment_structural_exclusions": sum(s["target"] == "excluded_by_scope" for s in treatment),
        "standalone_roots_with_changed_sentinel_in_heading_or_treatment_comparison": sum(
            any(r[k] for k in (
                "baseline_heading_sentinel_changed",
                "treatment_heading_sentinel_changed",
                "sentinel_changed_between_arms_by_format",
            ) if isinstance(r[k], bool))
            or any(r["sentinel_changed_between_arms_by_format"].values())
            for name, r in roots.items() if name.startswith("S")),
        "manuscript_draws_matching_design_direction": sum(roots[n]["matching_design_draws"] for n in ("M01", "M02")),
        "manuscript_draws_with_literal_quote_witness": sum(roots[n]["literal_grounding_witness_draws"] for n in ("M01", "M02")),
        "manuscript_roots_with_repeated_draw_sentinel_change": sum(
            len({s["sentinel"] for s in manuscript if s["root_id"] == name}) > 1 for name in ("M01", "M02")),
        "limitations": [
            "Four AI-authored roots; repetitions and shared manuscript draws are not independent roots.",
            "The judge may have supported an assessment in summary-only evidence; absence of an exact quote is not proof that its judgment was wrong.",
            "A literal quote proves textual occurrence, not semantic support or literary correctness.",
            "No full-bank score, human validation, population estimate, or candidate promotion follows."
        ],
        "source_analysis_sha256": EXPECTED,
    }

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python project.py <retained-private-analysis.json>")
    sys.stdout.buffer.write((json.dumps(project(sys.argv[1]), sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))
