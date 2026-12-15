"""Aggregate coverage failures in the completed outline study, without reader data."""
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

EXPECTED = "cc77e0faca331ccb488186da8742696e6af703d3e943796ed0dcdb16fc54081b"
DOMAINS = {"task", "skeleton", "causality", "arcs"}
RATE = "craft.narrative.character_arc.rate"


def rational(value):
    return Fraction(str(value))


def inspect_score(score):
    if score["bundle_id"] != "experimental.unspecified_outline_planning_v1":
        raise ValueError("Unexpected bundle")
    domains = score["domains"]
    if len(domains) != 4 or {d["domain_id"] for d in domains} != DOMAINS:
        raise ValueError("Unexpected domain set")
    if any(not d["active"] or d["score"]["observed"] is None for d in domains):
        raise ValueError("This diagnostic requires the observed active domains")
    if score["hard_gate_status"] != "VALID":
        raise ValueError("Unexpected hard gate")
    if sum(rational(d["nominal_points"]) for d in domains) != 100:
        raise ValueError("Unexpected nominal points")

    missing = {}
    for domain in domains:
        weights = domain["weights"]
        applicable = rational(weights["applicable"])
        if applicable <= 0:
            raise ValueError("Unexpected empty active domain")
        questions = domain["questions"]
        if sum(rational(q["weight"]) for q in questions if q["verdict"] != "NOT_APPLICABLE") != applicable:
            raise ValueError("Applicable weights do not reconcile")
        unassessed = [q for q in questions if q["verdict"] == "CANNOT_ASSESS"]
        if sum(rational(q["weight"]) for q in unassessed) != rational(weights["unassessed"]):
            raise ValueError("Unassessed weights do not reconcile")
        for q in unassessed:
            qid = q["question_id"]
            if qid in missing:
                raise ValueError("Repeated question ID")
            missing[qid] = (domain["domain_id"], rational(domain["nominal_points"]) * rational(q["weight"]) / applicable / 100)
    coverage = 1 - sum((part for _, part in missing.values()), Fraction())
    if abs(float(coverage) - score["coverage"]) > 0.000051:
        raise ValueError("Reconstructed coverage differs from reported coverage")
    eligible = score["status"] == "SCORED" and score["coverage"] >= 0.9
    if eligible != (coverage >= Fraction(9, 10)):
        raise ValueError("Exact and recorded eligibility differ")
    return eligible, coverage, missing


def main():
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("Frozen predictions do not match")
    source = json.loads(raw)
    if source["native_receipts_replayed"] != 230 or len(source["cases"]) != 23:
        raise ValueError("Unexpected completed continuation")
    scenarios = {
        "observed": lambda domain, qid: False,
        "resolve_rate_only": lambda domain, qid: qid == RATE,
        "resolve_all_causality_unknowns": lambda domain, qid: domain == "causality",
        "resolve_all_arc_unknowns": lambda domain, qid: domain == "arcs",
    }
    counts = {name: Counter() for name in scenarios}
    questions = defaultdict(Counter)
    domain_unassessed = Counter()
    for case in source["cases"]:
        if len(case["plots"]) != 2:
            raise ValueError("Expected two outlines per pair")
        pair = [inspect_score(plot["score"]) for plot in case["plots"]]
        for eligible, _, missing in pair:
            domain_unassessed.update({domain for domain, _ in missing.values()})
            for qid in missing:
                questions[qid]["eligible" if eligible else "provisional"] += 1
        for name, resolve in scenarios.items():
            flags = [coverage + sum((part for qid, (domain, part) in missing.items() if resolve(domain, qid)), Fraction()) >= Fraction(9, 10)
                     for _, coverage, missing in pair]
            counts[name]["eligible_outlines"] += sum(flags)
            counts[name]["eligible_pairs"] += all(flags)
    if counts["observed"] != {"eligible_outlines": 30, "eligible_pairs": 11}:
        raise ValueError("Observed coverage does not reproduce published result")
    out = {
        "policy": "outline_coverage_diagnosis_v1",
        "predictions_sha256": EXPECTED,
        "planned_pairs": 24,
        "completed_pairs": 23,
        "completed_outlines": 46,
        "missing_original_pairs": 1,
        "provisional_outlines": 16,
        "inactive_domains": 0,
        "domains_with_cannot_assess": dict(sorted(domain_unassessed.items())),
        "cannot_assess_by_question_and_observed_eligibility": {q: dict(sorted(counts.items())) for q, counts in sorted(questions.items())},
        "scenarios": {k: dict(v) for k, v in counts.items()},
        "limits": "Hypothetical scenarios only change whether previously unassessed weight counts as assessed. They do not establish the correct verdict, model ability, improved quality, actual eligibility, human alignment, or a valid change to the frozen study.",
    }
    sys.stdout.buffer.write((json.dumps(out, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: coverage_diagnosis_v1.py FROZEN_PREDICTIONS.json")
    main()
