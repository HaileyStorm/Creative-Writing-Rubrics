"""Recount stable cross-batch disagreements in the published five-run study."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

ARMS = ("hbq_batched_24", "hbq_single_batch")
STATES = {"YES", "NO", "NOT_APPLICABLE", "CANNOT_ASSESS"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("study_results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    digest = {}

    def read(path):
        raw = path.read_bytes()
        digest[path.relative_to(args.study_results).as_posix()] = hashlib.sha256(raw).hexdigest()
        return raw.decode("utf-8")

    leaves = json.loads(read(args.study_results / "leaf-repeatability.json"))
    banks = {}
    for arm in ARMS:
        runs = []
        for i in range(1, 6):
            path = args.study_results / arm / f"run-{i:02d}-verdicts.jsonl"
            rows = [json.loads(line) for line in read(path).splitlines()]
            bank = {r["question_id"]: r["verdict"] for r in rows}
            if len(rows) != 178 or len(bank) != 178 or set(bank.values()) - STATES:
                raise ValueError(f"invalid question bank: {path}")
            runs.append(bank)
        if any(set(run) != set(runs[0]) for run in runs):
            raise ValueError("within-arm question membership differs")
        reported = {x["question_id"]: x["labels"] for x in leaves[arm]}
        if set(reported) != set(runs[0]) or any(
            reported[q] != [run[q] for run in runs] for q in runs[0]
        ):
            raise ValueError("saved leaf summary does not match published run verdicts")
        banks[arm] = runs
    if set(banks[ARMS[0]][0]) != set(banks[ARMS[1]][0]):
        raise ValueError("cross-arm question membership differs")

    transitions = Counter()
    same_block = 0
    stable_same = stable_different = modal_different = 0
    stable_examples = []
    for q in sorted(banks[ARMS[0]][0]):
        a = [r[q] for r in banks[ARMS[0]]]
        b = [r[q] for r in banks[ARMS[1]]]
        ca, cb = Counter(a), Counter(b)
        if len(ca) == len(cb) == 1:
            if a[0] == b[0]:
                stable_same += 1
            else:
                stable_different += 1
                stable_examples.append({"question_id": q, "batched": a[0], "single": b[0]})
        modal_different += ca.most_common(1)[0][0] != cb.most_common(1)[0][0]
        same_block += sum(x == y for x, y in zip(a, b))
        transitions.update(itertools.product(a, b))

    result = {
        "study": "the-part-that-arrives-first-repeatability-v1",
        "input_sha256": dict(sorted(digest.items())),
        "questions": 178,
        "runs_per_arm": 5,
        "stable_in_both_arms_same_state": stable_same,
        "stable_in_both_arms_different_state": stable_different,
        "stable_different_examples": stable_examples,
        "different_modal_state": modal_different,
        "same_repetition_agreement": {"matches": same_block, "pairs": 890},
        "all_cross_run_agreement": {
            "matches": sum(v for (x, y), v in transitions.items() if x == y),
            "pairs": sum(transitions.values()),
        },
        "cross_run_transitions": [
            {"batched": a, "single": b, "count": count}
            for (a, b), count in sorted(transitions.items())
        ],
    }
    args.output.write_bytes((json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
