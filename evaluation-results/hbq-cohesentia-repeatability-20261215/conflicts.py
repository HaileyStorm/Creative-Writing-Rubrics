"""Check the conflict view on retained CoheSentia readings without publishing source text."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

from passages import PIN, index, read, overlap

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hbqrs.core import compile_bundle, load_modules, load_bundles, resolve_bundle
from hbqrs.editorial_findings import compare_readings, format_findings


def classify(x, y):
    left, right = ({s for s in spans if s[0] == 0} for spans in (x,y))
    if not left or not right:
        return "unavailable"
    if left == right:
        return "same_set"
    if left & right:
        return "same_span"
    shared = overlap(left,right)
    return "overlap" if shared >= .5 else "small_overlap" if shared else "disjoint"


def analyze(first, repeat, registry, bundles, *, shared=False):
    modules = load_modules(registry)
    bundle = resolve_bundle(load_bundles(bundles), "research.idest_comprehensibility_v1")
    a = index(first, "live-cohesentia-v1")
    b = index(repeat, "live-repeatability-v1")
    digest = sha256()
    counts, states = Counter(), Counter()
    affected = 0
    links = Counter()
    for story in sorted(b):
        records = [a[story], b[story]]
        original, later = [read(record, digest, Counter()) for record in records]
        directory = records[0][0]
        sources = {"artifact": (directory/"story.txt").read_bytes(),
                   "context:1": (directory/"title.txt").read_bytes()}
        runs = [(json.loads(raw), [json.loads(line) for line in path.read_bytes().splitlines()])
                for _,raw,path in records]
        contract = (directory/"contract.json").read_bytes()
        if sha256(contract).hexdigest() != runs[0][0]["configuration"]["task_contract"]["sha256"]:
            raise ValueError("Task contract changed")
        compiled = compile_bundle(modules, bundle, task_contract=json.loads(contract))
        if shared:
            by_pass = []
            groups = []
            for reading in (original, later):
                linked = set()
                cited = defaultdict(set)
                for q,(state,left) in reading.items():
                    if state != "NO":
                        continue
                    for source,start,end in left:
                        if source == 0:
                            cited[start,end].add(q)
                    links["no"] += 1
                    for k,(answer,right) in reading.items():
                        if answer != "YES":
                            continue
                        value = overlap({span for span in left if span[0] == 0}, right)
                        if value >= .5:
                            linked.add((q,k))
                            links["exact" if value == 1 else "overlap"] += 1
                links["linked_no"] += len({q for q,_ in linked})
                by_pass.append(linked)
                groups.append({(span,tuple(sorted(ids))) for span,ids in cited.items() if len(ids)>1})
                links["no_groups"] += len(groups[-1])
            links["repeated_no_groups"] += len(groups[0] & groups[1])
            links["stories_with_no_groups"] += int(any(groups))
            links["repeated_links"] += len(by_pass[0] & by_pass[1])
            links["stories_with_links"] += int(any(by_pass))
            for order, expected_links in ((runs,by_pass),(runs[::-1],by_pass[::-1])):
                report = compare_readings(compiled, order, shared_passages=True, source_bytes=sources)
                found = [(link["reading"], row["question_id"], link["yes_question_id"])
                         for row in report["findings"] for link in row.get("shared_passages", [])]
                expected_set = {(i,q,k) for i,pairs in enumerate(expected_links,1) for q,k in pairs}
                if set(found) != expected_set or len(found) != len(expected_set):
                    raise ValueError("Cross-question links differ")
                expected_groups = groups if order is runs else groups[::-1]
                actual = [(g["reading"],tuple(g["span_bytes"]),tuple(sorted(g["question_ids"])))
                          for g in report["no_passage_groups"]]
                if sorted(actual) != sorted((i,s,q) for i,p in enumerate(expected_groups,1) for s,q in p):
                    raise ValueError("Shared criticism groups differ")
            continue
        expected = {}
        for q,(x,left) in original.items():
            y,right = later[q]
            states[x+"->"+y] += 1
            if {x,y} == {"YES","NO"}:
                expected[q] = classify(left,right)
        affected += bool(expected)
        counts.update(expected.values())
        for order in (runs, runs[::-1]):
            report = compare_readings(compiled, order, conflict_evidence=True, source_bytes=sources)
            text = format_findings(report)
            observed = {}
            for row in report["findings"]:
                q = row["question_id"]
                details = row.get("conflict_passage_comparisons", [])
                if q not in expected:
                    if details or "conflict_yes_evidence" in row or "repeat_no_evidence" in row:
                        raise ValueError("Unrelated later evidence")
                    continue
                pair, = details
                no = row["reading_states"].index("NO")+1
                if (pair["first_no"],pair["yes"]) != (no,3-no):
                    raise ValueError("Reading attribution differs")
                observed[q] = pair["relation"]
            if observed != expected or text.count("Artifact quotes for NO reading ") != len(expected):
                raise ValueError("Conflict view differs from independent span count")
    if digest.hexdigest() != PIN:
        raise ValueError("Run or verdict history changed")
    if shared:
        return dict(stories=len(b), links=links, run_and_verdict_sha256=PIN, orders_checked=2)
    return dict(stories=len(b), affected=affected, transitions=states, conflicts=counts,
                run_and_verdict_sha256=PIN, orders_checked=2)


if __name__ == "__main__":
    shared = sys.argv[-1] == "--shared"
    args = sys.argv[1:-1] if shared else sys.argv[1:]
    print(json.dumps(analyze(*map(Path,args), shared=shared),sort_keys=True,indent=2))
