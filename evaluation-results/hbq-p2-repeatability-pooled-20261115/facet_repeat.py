"""Matched later-cycle P2 rank and drift check on previously accepted responses."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"psychdepth-strategy-20261223"))
from facets import FACETS

PINS = {
    "snapshot008-score-components-20261114.json":"434b8963d8b7d55b1d16445c23d63065e4eae5e37bd40dd6816b0fe2f6b06bc7",
    "story3-complete-repeat-score-20261114.json":"4ac439e2647b6ff323b42868eaf139736a5bd7155526ebc3f6ac7230c84c716c",
    "incremental-repeatability-018.json":"75155efd2385f3e5b7750d71c82ed014dd155fd7e86d7225c85464a2ff1d12aa",
}


def read(path, digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError("Source changed")
    return json.loads(raw, parse_float=F)


def saved(ref):
    return read(ref["path"],ref["sha256"])


def summarize(scores,full):
    ranks = Counter()
    for a,b in combinations(scores,2):
        x,y = (scores[a][i]-scores[b][i] for i in (1,2))
        ranks["stable" if x*y>0 else "reversed" if x*y<0 else
              "both_tied" if x==y==0 else "one_tie"] += 1
    drift = [abs(x[1]-x[2]) for x in scores.values()]
    values = [v for x in scores.values() for v in x.values()]
    same = [sum((scores[a][i]-scores[b][i])*(full[a][i]-full[b][i])>0
                for a,b in combinations(scores,2)) for i in (1,2)]
    return dict(ranks=dict(ranks),same_strict_as_full=same,unchanged=drift.count(0),mean_absolute_points=float(sum(drift)*100/3),
                maximum_absolute_points=float(max(drift)*100),floor=values.count(0),ceiling=values.count(1),
                near_floor=sum(v<=F(1,10) for v in values),near_ceiling=sum(v>=F(9,10) for v in values))


def main(root):
    first,last,snapshot = [read(root/k,v) for k,v in PINS.items()]
    manifest = saved(first["manifest_ref"])
    requests = {r["logical_id"]:r for r in manifest["requests"]}
    ids = list(dict.fromkeys(r["story_id"] for r in requests.values()))
    planned = {k:r for k,r in requests.items() if r["cycle"] in (1,2)}
    terminals = {t["logical_id"]:t for t in map(saved,snapshot["accepted_terminal_refs"])}
    if len(ids)!=3 or len(planned)!=144 or not planned.keys()<=terminals.keys():
        raise ValueError("Incomplete later cycles")
    scores = {m:defaultdict(dict) for m in ("full","balanced","pooled","weakest","ttcw14")}
    banks = defaultdict(dict)
    matched = {}
    by_response = {}
    for logical,r in planned.items():
        t = terminals[logical]
        if t["state"]!="accepted" or not t["no_resend"]:
            raise ValueError("Unaccepted terminal")
        ref = t.get("evidence",t)["response"]
        response = saved(ref)["verdicts"]
        a,i = r["story_id"],r["cycle"]
        packet = a,r["arm"],r["batch_number"]
        binding = r["source_path"],r["prompt_sha256"],r["schema_sha256"]
        if matched.setdefault(packet,binding)!=binding:
            raise ValueError("Repeat binding differs")
        if r["arm"]=="hbq":
            by_response[logical] = ref
            for q in response:
                banks[a,i][q["question_id"]] = q["verdict"]
        else:
            if len(response)!=14 or not all(q["verdict"] in ("YES","NO") for q in response):
                raise ValueError("Incomplete comparator")
            scores["ttcw14"][a][i] = F(sum(q["verdict"]=="YES" for q in response),14)
    for report in (first,last):
        for offset,bank in enumerate(report["banks"]):
            a = ids[int(bank["story"].split("-")[1])-1]
            i = bank["cycle"]
            refs = report["accepted_response_commitments"][23*offset:23*(offset+1)]
            planned_ids = {k for k,r in planned.items() if r["story_id"]==a and r["cycle"]==i and r["arm"]=="hbq"}
            if {x["response"]["sha256"] for x in refs}!={by_response[k]["sha256"] for k in planned_ids}:
                raise ValueError("Saved score does not match responses")
            scores["full"][a][i] = bank["final_score"]["observed"]/F(100)
    for (a,i),bank in banks.items():
        if len(bank)!=178:
            raise ValueError("Incomplete bank")
        parts = []
        total = Counter()
        for module,keys in FACETS.items():
            counts = Counter(bank[module+"."+k] for k in keys)
            total.update(counts)
            parts.append(F(counts["YES"],counts["YES"]+counts["NO"]))
        scores["balanced"][a][i] = sum(parts)/3
        scores["pooled"][a][i] = F(total["YES"],total["YES"]+total["NO"])
        scores["weakest"][a][i] = min(parts)
    if len(matched)!=72 or any(set(s)!=set(ids) for s in scores.values()):
        raise ValueError("Unmatched stories")
    flips = {m:sum(banks[a,1][m+"."+k]!=banks[a,2][m+"."+k] for a in ids for k in keys)
             for m,keys in FACETS.items()}
    print(json.dumps(dict(inputs=PINS,stories=3,cycles=[1,2],changed_states=flips,
                          methods={m:summarize(s,scores["full"]) for m,s in scores.items()}),sort_keys=True,indent=2))


if __name__=="__main__":
    main(Path(sys.argv[1]))
