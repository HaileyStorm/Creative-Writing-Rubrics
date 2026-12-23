"""Admission-stratified P5 baseline; these are not graded P6 responses."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from prepare import inputs, read, digest, HERE, PROPOSALS
from cycle_zero import MANIFEST, REPORTS, ARMS


def historical(owner, frozen):
    manifest = read(owner/"p5-sol-successor-003/frozen-manifest.json", MANIFEST)
    proposals = read(HERE/"proposals.json", PROPOSALS)
    drafts = {k: (f, arms["static"]["question"], texts) for k, f, _, arms, texts in inputs()}
    planned = {}
    banks = {}
    for q in manifest["requests"]:
        if q["endpoint"] != "sol" or q["arm"] != "hbq":
            continue
        form = q["form"]
        target = proposals[form]["replace"]
        if target not in q["question_ids"]:
            continue
        name = "compiled/" + q["bundle_id"] + ".json"
        pin = manifest["artifacts"][name]["sha256"]
        if name not in banks:
            bank = read(frozen/name, pin)
            banks[name] = {r["question"]["id"]: r["question"]["text"] for r in bank["domain_questions"]}
        f, wording, versions = drafts[q["group_id"]]
        expected = digest(versions[ARMS[q["intervention"]]])
        if (form != f or q["compiled_sha256"] != pin or banks[name][target] != wording
                or [s["sha256"] for s in q["sources"]] != [expected]):
            raise ValueError("Criterion, bank or draft differs")
        planned[q["logical_id"]] = q, target
    if len(planned) != 54:
        raise ValueError("Unexpected historical schedule")
    groups = defaultdict(Counter)
    threads = set()
    for folder, pin in REPORTS.items():
        report = read(owner/folder/"report.json", pin)
        if report["manifest_sha256"] != MANIFEST:
            raise ValueError("Different schedule")
        for x in read(owner/folder/"private-admitted-records.json", report["private_admitted_records_sha256"]):
            key = x["request"]["logical_id"]
            if key not in planned:
                continue
            q, target = planned.pop(key)
            if (q != x["request"] or not x["native_and_semantic_admitted"]
                    or x["native_thread_id"] in threads or type(x["tools_off"]) is not bool):
                raise ValueError("Admission differs")
            threads.add(x["native_thread_id"])
            v, = [v for v in x["response"]["verdicts"] if v["question_id"] == target]
            group = q["form"] + "_cycle_" + str(q["repeat"])
            groups[group][("tools_off_" if x["tools_off"] else "unproven_") + v["verdict"]] += 1
    if planned:
        raise ValueError("Missing historical judgments")
    return dict(manifest=MANIFEST, reports=REPORTS, proposals=PROPOSALS, groups=groups)


if __name__ == "__main__":
    print(json.dumps(historical(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
