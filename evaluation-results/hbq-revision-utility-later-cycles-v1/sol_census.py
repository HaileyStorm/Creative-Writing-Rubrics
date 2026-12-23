"""Reconcile all planned Sol P5 requests and compare matched three-cycle HBQ states."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from cycle_zero import MANIFEST, DISPOSITIONS, REPORTS, read, digest
from target_changes import DEVELOPMENT, PINS, ARMS


def analyze(owner, dispositions):
    manifest = read(owner/"p5-sol-successor-003/frozen-manifest.json", MANIFEST)
    statuses = read(dispositions, DISPOSITIONS)
    if statuses["manifest_sha256"] != MANIFEST:
        raise ValueError("Unmatched disposition ledger")
    ledger = {(x["logical_id_sha256"], x["request_sha256"]): x for x in statuses["rows"]}
    planned = [q for q in manifest["requests"] if q["endpoint"] == "sol"]
    if len(ledger) != len(statuses["rows"]) or len(ledger) != len(planned) or len(planned) != 1296:
        raise ValueError("Unexpected plan inventory")
    originals = read(DEVELOPMENT/"originals-development.json", PINS["originals"])["drafts"]
    revisions = read(DEVELOPMENT/"revisions-development.json", PINS["revisions"])["revisions"]
    texts = {(r["root_id"], r.get("method", "original")): digest(r["text"])
             for r in originals + revisions}
    saved, threads = {}, set()
    for folder, pin in REPORTS.items():
        report = read(owner/folder/"report.json", pin)
        if report["manifest_sha256"] != MANIFEST:
            raise ValueError("Unmatched admission report")
        for x in read(owner/folder/"private-admitted-records.json", report["private_admitted_records_sha256"]):
            key = x["request"]["logical_id"]
            if (key in saved or not x["native_thread_id"] or x["native_thread_id"] in threads
                    or not x["native_and_semantic_admitted"] or type(x["tools_off"]) is not bool):
                raise ValueError("Invalid or duplicate admission")
            saved[key] = x
            threads.add(x["native_thread_id"])

    counts = defaultdict(lambda: defaultdict(Counter))
    banks, panels = defaultdict(list), defaultdict(list)
    repeats = defaultdict(dict)
    prompts = set()
    for q in planned:
        arm, t, f, root = q["arm"], q["repeat"], q["form"], q["group_id"]
        group = f + "_cycle_" + str(t)
        d = ledger.pop((digest(q["logical_id"]), q["request_sha256"]))
        if not d["no_resend"] or d["planned_hbq_leaves"] != len(q["question_ids"]):
            raise ValueError("Changed reservation or leaf count")
        x = saved.pop(q["logical_id"], None)
        state = d["historical_terminal_state"]
        if (x is not None) != (state == "accepted") or (x and x["request"] != q):
            raise ValueError("Admission differs from plan or disposition")
        if x:
            state = "tools_off" if x["tools_off"] else "tools_unproven"
        counts[group][arm][state] += 1
        panels[group, root].append(state)
        prompts.add(q["prompt_sha256"])
        name = ARMS[q["intervention"]]
        if arm == "pairwise":
            order = q["pair_interventions"]
            display = order if q["orientation"] == "AB" else order[::-1]
            expected = {side: texts[root, ARMS[v]] for side, v in zip("AB", display, strict=True)}
            actual = {s["side"]: s["sha256"] for s in q["sources"]}
        elif arm == "preservation":
            expected = {"reference": texts[root, "original"], "candidate": texts[root, name]}
            actual = {s["role"]: s["sha256"] for s in q["sources"]}
        else:
            expected, actual = [texts[root, name]], [s["sha256"] for s in q["sources"]]
        if expected != actual:
            raise ValueError("Source mismatch")
        if arm != "hbq":
            continue
        questions = q["question_ids"]
        counts[group]["hbq_leaves"][state] += len(questions)
        banks[group, root, name].append(state)
        values = x["response"]["verdicts"] if x else []
        if x and [v["question_id"] for v in values] != questions:
            raise ValueError("Different leaf order")
        key = f, root, name, q["batch_index"]
        condition = {k: v for k, v in q.items() if k not in (
            "endpoint_ordinal", "logical_id", "logical_sample_id", "ordinal", "repeat", "request_sha256")}
        if t in repeats[key]:
            raise ValueError("Duplicate cycle")
        repeats[key][t] = condition, state, [v["verdict"] for v in values]
    if saved or ledger:
        raise ValueError("Unmatched requests")

    def classify(states):
        if set(states) == {"tools_off"}:
            return "all_tools_off"
        if set(states) <= {"tools_off", "tools_unproven"}:
            return "complete_tools_unproven" if "tools_off" not in states else "complete_mixed"
        return "incomplete"

    for (group, _, _), seq in banks.items():
        counts[group]["banks"][classify(seq)] += 1
    for (group, _), seq in panels.items():
        counts[group]["root_cycles"][classify(seq)] += 1
    matched = defaultdict(Counter)
    for (form, _, _, _), slots in repeats.items():
        if set(slots) == {0}:
            continue
        if set(slots) != {0, 1, 2} or any(slots[t][0] != slots[0][0] for t in (1, 2)):
            raise ValueError("Unmatched repeat conditions")
        c = matched[form]
        status = classify([v[1] for v in slots.values()])
        c[status] += len(slots[0][0]["question_ids"])
        if status == "all_tools_off":
            for a, b, d in zip(*(slots[t][2] for t in range(3)), strict=True):
                c["stable_"+a if a == b == d else "changed"] += 1
                if "NO" in (a, b, d):
                    c["ever_NO"] += 1
    return dict(manifest=MANIFEST, dispositions=DISPOSITIONS, reports=REPORTS, groups=counts,
                distinct_planned_prompts=len(prompts), saved_threads=len(threads), three_cycle_leaves=matched)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), sort_keys=True, indent=2))
