"""Reproduce aggregate, post-hoc coverage diagnostics from private inputs."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

FREEZE_SHA = "8a2ff711a79f741c823de3dad475c19db4f39216b1afe3a0c17d9c7dd2fac3dd"
BUNDLE_SHA = "711ec8c63886bda119de68ac03eb202ffb2136eaa0200db17ac03de6eb15e704"


def load(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Private input differs from its recorded commitment")
    return json.loads(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("freeze", type=Path)
    p.add_argument("compiled_bundle", type=Path)
    a = p.parse_args()
    freeze, bundle = load(a.freeze, FREEZE_SHA), load(a.compiled_bundle, BUNDLE_SHA)
    groups = defaultdict(list)
    for q in bundle["domain_questions"]:
        groups[q["domain_id"]].append(q)
    points = {d["domain_id"]: d["points"] for d in bundle["domains"]}
    threshold = bundle["coverage_policy"]["minimum_weighted_coverage"]
    if len(freeze["cases"]) != 12 or threshold != 0.88:
        raise ValueError("Unexpected study geometry")
    all_ca = selected_ca = after_below = 0
    for case in freeze["cases"]:
        states = case["cwr"]["verdict_states"]
        all_ca += sum(s == "CANNOT_ASSESS" for s in states.values())
        coverage = {}
        for domain, questions in groups.items():
            if domain in ("task", "form"):
                selected_ca += sum(states[q["question"]["id"]] == "CANNOT_ASSESS" for q in questions)
            assessed = sum(q["effective_weight"] for q in questions if states[q["question"]["id"]] in ("YES", "NO"))
            applicable = sum(q["effective_weight"] for q in questions if states[q["question"]["id"]] != "NOT_APPLICABLE")
            coverage[domain] = assessed / applicable if applicable else None

        def weighted(skip):
            active = [k for k, v in coverage.items() if v is not None and k not in skip]
            return sum(points[k] * coverage[k] for k in active) / sum(points[k] for k in active)

        if round(weighted(set()), 4) != case["cwr"]["coverage"]:
            raise ValueError("Saved original coverage was not reproduced")
        after_below += weighted({"task", "form"}) < threshold
    print(json.dumps({"policy": "deepspeare_posthoc_domain_coverage_v1",
                      "all_cannot_assess": all_ca, "task_and_form_cannot_assess": selected_ca,
                      "most_still_below_threshold_after_omission": after_below > len(freeze["cases"]) / 2},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
