"""Recount the original and CRLF-projected representation pairs, offline."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

PROFILE = "a781feea1f5ccf80c8dfad63fe78ca0b5187c81b632eaa924588110d130130e5"
CONTEXTS = ("raw_full", "anchored_map", "summary_only")
CONTRACT = "unscored_dependency_diagnostic"


def read(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Input differs: " + path.name)
    return json.loads(raw)


def extract(response, arm, row):
    if arm == "hbq":
        leaves = response["verdicts"]
        states = {v["question_id"]: v["verdict"] for v in leaves}
        if len(leaves) != 3 or len(states) != 3 or set(states) != set(row["question_ids"]):
            raise ValueError("Unexpected diagnostic questions")
        return states
    return None if response["status"] == "CANNOT_ASSESS" else response["result"]["score"]


def contrast(left, right, arm):
    pairs = [(left[key], right[key]) for key in left.keys() & right.keys()]
    if arm == "hbq":
        if any(a.keys() != b.keys() for a, b in pairs):
            raise ValueError("Mismatched leaves")
        transitions = Counter(a[k]+"->"+b[k] for a, b in pairs for k in a)
        return dict(paired_requests=len(pairs), observed=sum(transitions.values()),
                    planned=54, transitions=dict(transitions))
    changes = [b-a for a, b in pairs if a is not None and b is not None]
    return dict(paired_requests=len(pairs), observed=len(changes), planned=18,
                signed_sum=sum(changes), absolute_sum=sum(map(abs, changes)),
                equal=changes.count(0))


def main(root, output):
    profile = read(root/"profile.json", PROFILE)
    report = read(root/"report.json", profile["report_sha256"])
    inventory = read(root/"private/inventory.json", profile["inventory_sha256"])
    ledger = read(root/"private/ledger.json", profile["private_ledger_sha256"])
    records = {r["request_sha256"]: r for r in ledger}
    if len(records) != len(ledger) or len(inventory) != 464:
        raise ValueError("Unexpected inventory")
    result = {}
    for arm in ("hbq", "holistic"):
        banks = {policy: defaultdict(dict) for policy in ("strict", "projected")}
        planned = defaultdict(set)
        for item in inventory:
            r = item["request"]
            if (r["contract"], r["endpoint"], r["arm"]) != (CONTRACT, "sol", arm):
                continue
            context = r["context_arm"]
            key = (r["work_id"], r["case_id"], r["repeat"])
            if key in planned[context]:
                raise ValueError("Duplicate diagnostic request")
            planned[context].add(key)
            if item["state"] != "accepted":
                if item["strict_state"] == "accepted":
                    raise ValueError("Lost original acceptance")
                continue
            record = records[r["request_sha256"]]
            if record["logical_sample_id"] != r["logical_sample_id"] or record["new_votes"]:
                raise ValueError("Changed observation")
            value = extract(record["original_response"], arm, r)
            if value != extract(record["response"], arm, r):
                raise ValueError("State or rating changed")
            banks["projected"][context][key] = value
            if item["strict_state"] == "accepted":
                banks["strict"][context][key] = value
        if set(planned) != set(CONTEXTS) or any(len(v) != 18 or v != planned["raw_full"] for v in planned.values()):
            raise ValueError("Planned representation matrix changed")
        result[arm] = {}
        for policy, bank in banks.items():
            entry = {"accepted_requests": {c: len(bank[c]) for c in CONTEXTS}}
            for left, right in combinations(CONTEXTS, 2):
                row = contrast(bank[left], bank[right], arm)
                entry[left+"->"+right] = row
                if policy != "projected":
                    continue
                key = ["representation_access", CONTRACT, "sol", arm, left, right]
                saved, = [x for x in report["matched_comparisons"] if x["comparison"] == key]
                if arm == "hbq":
                    expected = {t["left"]+"->"+t["right"]: t["count"] for t in saved["native_state_transitions"]}
                    if row["transitions"] != expected:
                        raise ValueError("Transition recount differs")
                else:
                    old = saved["native_rating_difference"]
                    n = row["observed"]
                    if (n != old["observed_pairs"] or row["signed_sum"]/n != old["mean_signed_right_minus_left"]
                            or row["absolute_sum"]/n != old["mean_absolute_native_difference"]
                            or row["equal"]/n != old["exact_agreement"]):
                        raise ValueError("Rating recount differs")
            result[arm][policy] = entry
    with output.open("x", encoding="utf8", newline="\n") as f:
        json.dump(dict(profile_sha256=PROFILE, comparisons=result), f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
