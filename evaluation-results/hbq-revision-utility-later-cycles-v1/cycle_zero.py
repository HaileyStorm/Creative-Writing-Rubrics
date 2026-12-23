"""Count cycle-zero revision opportunities, separating saved tools-off evidence."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

from target_changes import ARMS, DEVELOPMENT, PINS, digest, read

MANIFEST = "2bfa2df083cf3d39ccadac4a236665f10de62d73b3b72c541dee064b057f4ec7"
DISPOSITIONS = "07bb0e64f19afa2e22fc096e99515859b91529ee1d4bb30aac73f20efd0bc8f2"
REPORTS = {
    "p5-original-historical-admission-027": "509cb781315518c9336e130568b5d159550ac23dd1274bac9ad8189df4e423c5",
    "p5-sol002-historical-admission-023": "4f2c8a8d9c5d1e1fe1fdae0091ef06f149c806bcfcd4a21898d22dfe69686315",
    "p5-sol-terminal-admission-021": "e437aeffa95c6dbebe71642530b9ed1ce9dc4a9bfe97f4eadfc4441b85837328",
}


def analyze(owner, dispositions):
    manifest = read(owner/"p5-sol-successor-003/frozen-manifest.json", MANIFEST)
    design = read(DEVELOPMENT/"evaluation-design.json", manifest["design_sha256"])["analysis"]
    targets = {r["root_id"]: set(r["criterion_ids"])
               for r in design["intended_criterion_ids_for_post_judgment_join_only"]}
    feedback = read(DEVELOPMENT/"feedback-development.json", PINS["feedback"])["feedbacks"]
    if targets != {r["root_id"]: {k for issue in r["issues"] for k in issue["criterion_ids"]}
                   for r in feedback if r["method"] == "cwr"}:
        raise ValueError("Feedback targets differ from frozen design")
    originals = read(DEVELOPMENT/"originals-development.json", PINS["originals"])["drafts"]
    revisions = read(DEVELOPMENT/"revisions-development.json", PINS["revisions"])["revisions"]
    sources = {(r["root_id"], r.get("method", "original")): digest(r["text"])
               for r in originals + revisions}
    statuses = read(dispositions, DISPOSITIONS)
    if statuses["manifest_sha256"] != MANIFEST:
        raise ValueError("Disposition manifest differs")
    by_id = {(r["logical_id_sha256"], r["request_sha256"]): r for r in statuses["rows"]}
    admitted = {}
    for folder, pin in REPORTS.items():
        report = read(owner/folder/"report.json", pin)
        if report["manifest_sha256"] != MANIFEST:
            raise ValueError("Admission manifest differs")
        for x in read(owner/folder/"private-admitted-records.json", report["private_admitted_records_sha256"]):
            key = x["request"]["logical_id"]
            if key in admitted:
                raise ValueError("Overlapping historical admissions")
            admitted[key] = x

    packets, matrix, threads = Counter(), defaultdict(dict), set()
    for q in manifest["requests"]:
        if (q["endpoint"], q["repeat"], q["arm"]) != ("sol", 0, "hbq"):
            continue
        root, form, arm = q["group_id"], q["form"], ARMS[q["intervention"]]
        if ((root in design["clean_execution_root_ids"]) != (form != "excerpt")
                or [s["sha256"] for s in q["sources"]] != [sources[root, arm]]):
            raise ValueError("Source or exception stratum mismatch")
        d = by_id[digest(q["logical_id"]), q["request_sha256"]]
        x = admitted.get(q["logical_id"])
        if x is None:
            if d["historical_terminal_state"] == "accepted":
                raise ValueError("Missing accepted request")
            packets[d["historical_terminal_state"]] += 1
            continue
        if (x["request"] != q or x["native_thread_id"] in threads or not x["native_and_semantic_admitted"]
                or d["historical_terminal_state"] != "accepted" or not d["no_resend"]
                or type(x["tools_off"]) is not bool):
            raise ValueError("Historical admission differs")
        threads.add(x["native_thread_id"])
        packets["tools_off" if x["tools_off"] else "unproven"] += 1
        values = x["response"]["verdicts"]
        if [v["question_id"] for v in values] != q["question_ids"]:
            raise ValueError("Different question inventory")
        for v in values:
            k = v["question_id"]
            if k in targets[root]:
                entry = matrix[form, root, k]
                if arm in entry:
                    raise ValueError("Duplicate target")
                entry[arm] = (v["verdict"], x["tools_off"])
    if (packets.total() != 684 or len(matrix) != sum(map(len, targets.values()))
            or any(set(b) != set(ARMS.values()) for b in matrix.values())):
        raise ValueError("Unexpected coverage")
    results = {}
    for form in ("story", "poem", "excerpt"):
        banks = [b for (f, _, _), b in matrix.items() if f == form]
        triples = defaultdict(Counter)
        qualified = defaultdict(Counter)
        pairs = defaultdict(Counter)
        for bank in banks:
            flags = "".join("1" if bank[k][1] else "0" for k in ARMS.values())
            triples[flags]["/".join(bank[k][0] for k in ARMS.values())] += 1
            for arm, (state, ok) in bank.items():
                if ok:
                    qualified[arm][state] += 1
            for a, b in combinations(ARMS.values(), 2):
                if bank[a][1] and bank[b][1]:
                    pairs[a+"/"+b][bank[a][0]+"/"+bank[b][0]] += 1
        results[form] = dict(targets=len(banks), generic_exception=form == "excerpt",
                             tools_off_states=qualified, tools_off_pairs=pairs,
                             triples_by_tools_off_mask=triples)
    return dict(forms=results, arm_order=list(ARMS.values()), packets=packets,
                manifest_sha256=MANIFEST, design_sha256=manifest["design_sha256"],
                dispositions_sha256=DISPOSITIONS, report_hashes=REPORTS)


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
