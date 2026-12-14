"""Describe four-state repeatability in the published one-story study."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

STATES = ("YES", "NO", "CANNOT_ASSESS", "NOT_APPLICABLE")
SOURCE_SHA256 = "852bce7352fab0f6d341c9d9249bf0bd4bf844f4522cbf3f6669188f584b03ae"
ARMS = ("hbq_batched_24", "hbq_single_batch")


def analyze(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("unexpected published input bytes")
    obj = json.loads(raw)
    banks = {}
    for arm in ARMS:
        rows = obj[arm]
        bank = {row["question_id"]: row["labels"] for row in rows}
        if len(rows) != 178 or len(bank) != len(rows):
            raise ValueError("unexpected leaf count or duplicate identity")
        if any(len(labels) != 5 or any(x not in STATES for x in labels)
               for labels in bank.values()):
            raise ValueError("unexpected repeat labels")
        banks[arm] = bank
    if banks[ARMS[0]].keys() != banks[ARMS[1]].keys():
        raise ValueError("leaf memberships differ")
    manifest = json.loads((path.parent / "manifest.json").read_bytes())
    for arm, bank in banks.items():
        for i in range(5):
            name = f"{arm}/run-{i + 1:02}-verdicts.jsonl"
            content = (path.parent / name).read_bytes()
            if hashlib.sha256(content).hexdigest() != manifest["files"][name]["sha256"]:
                raise ValueError("published verdict file differs from manifest")
            rows = [json.loads(line) for line in content.splitlines()]
            current = {row["question_id"]: row["verdict"] for row in rows}
            if len(rows) != 178 or len(current) != 178:
                raise ValueError("unexpected verdict identity count")
            if current != {qid: labels[i] for qid, labels in bank.items()}:
                raise ValueError("leaf table does not match saved verdicts")

    def summarize(pairs):
        matrix = {a: {b: 0 for b in STATES} for a in STATES}
        for a, b in pairs:
            matrix[a][b] += 1
        total = sum(map(sum, (r.values() for r in matrix.values())))
        definite = sum(matrix[a][b] for a in STATES[:2] for b in STATES[:2])
        agree = sum(matrix[s][s] for s in STATES)
        definite_agree = matrix["YES"]["YES"] + matrix["NO"]["NO"]
        return {"matrix": matrix, "pair_observations": total,
                "same_state": agree, "both_definite": definite,
                "both_definite_same": definite_agree}

    result = {"input_sha256": SOURCE_SHA256, "leaf_count": 178,
              "verdict_files_checked": 10,
              "within_arm": {}, "between_arms_all_cross_repeat_pairs": None}
    for arm, bank in banks.items():
        all_five = {state: sum(labels == [state] * 5 for labels in bank.values())
                    for state in STATES}
        pairs = (p for labels in bank.values() for p in itertools.combinations(labels, 2))
        result["within_arm"][arm] = {"all_five_same_state": all_five,
                                      **summarize(pairs)}
    result["between_arms_all_cross_repeat_pairs"] = summarize(
        (a, b) for qid in banks[ARMS[0]]
        for a in banks[ARMS[0]][qid] for b in banks[ARMS[1]][qid])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.input), indent=2))


if __name__ == "__main__":
    main()
