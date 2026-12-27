"""Two works, one repeated: describe differences without scoring partial banks."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

from access import HANDOFF
from admission import PROFILE, read
from tail_evidence import analyze as tail

BOOKS = ("pg43", "pg209")
BINARY = {"YES","NO"}


def contrasts(a,b):
    pairs = [(a[q],b[q]) for q in a.keys() & b.keys()]
    states = Counter(x+"->"+y for x,y in pairs)
    return dict(matched=len(pairs), states=states,
                both_binary=sum(x in BINARY and y in BINARY for x,y in pairs),
                opposed=sum({x,y}==BINARY for x,y in pairs),
                missing_both=219-len(a.keys() | b.keys()),
                only_first=len(a.keys()-b.keys()), only_second=len(b.keys()-a.keys()))


def repeat(a,b,c):
    # Only the first book has a second reading. Hold the second book fixed.
    keys = a.keys() & b.keys() & c.keys()
    both = [q for q in keys if {a[q],b[q],c[q]} <= BINARY]
    counts = Counter()
    for q in both:
        if a[q]!=b[q]:
            counts["persistent" if c[q]!=b[q] else "lost"] += 1
        else:
            counts["new" if c[q]!=b[q] else "tied"] += 1
    return dict(matched=len(keys), binary=len(both), distinctions=counts,
                all_state_changes=Counter(a[q]+"->"+c[q] for q in keys if a[q]!=c[q]),
                first_opposed=sum({a[q],b[q]}==BINARY for q in keys),
                repeat_opposed=sum({c[q],b[q]}==BINARY for q in keys))


def comparator(row, arm):
    def scores(x):
        if x["status"]!="SCORED":
            raise ValueError("Unscored comparator")
        r = x["result"]
        if arm=="holistic":
            return dict(overall=r["score"])
        dimensions = {d["dimension_id"]:d["score"] for d in r["dimensions"]}
        if len(dimensions)!=6:
            raise ValueError("Unexpected dimensions")
        return dict(overall=r["overall_score"], dimensions=dimensions)
    result = scores(row["response"])
    if result!=scores(row["original_response"]):
        raise ValueError("Changed scores")
    return result


def analyze(root, copy):
    profile = read(root/"profile.json",PROFILE)
    inventory = read(root/"private/inventory.json",profile["inventory_sha256"])
    ledger = read(root/"private/ledger.json",profile["private_ledger_sha256"])
    records = {r["request_sha256"]:r for r in ledger}
    base = root.parent/"judging-frozen-001"
    handoff = read(base/"source-index/agent-handoff.json",HANDOFF)
    sources = {Path(s["file"]).stem:s["narrative_sha256_utf8"] for s in handoff["sources"]}
    packets, measures, reordered = {}, {}, []
    banks = defaultdict(dict)
    for item in inventory:
        r = item["request"]
        if (r["contract"],r["endpoint"])!=("whole_work_baseline","sol"):
            continue
        w,t,arm = r["work_id"],r["repeat"],r["arm"]
        if t>1 or (t and arm!="hbq"):
            continue
        if r["context_arm"]!="raw_full":
            raise ValueError("Expected full text")
        if arm=="hbq":
            key = r["batch"]
            binding = (r["compiled_sha256"],r["schema_sha256"],r["question_ids"])
            if packets.setdefault(key,binding)!=binding:
                raise ValueError("Different question packets")
        if item["state"]!="accepted":
            continue
        row = records[r["request_sha256"]]
        if (row["source_commitments"]["available"]["sha256"]!=sources[w] or row["new_votes"]
                or row["logical_sample_id"]!=r["logical_sample_id"]):
            raise ValueError("Wrong source or reading")
        strict = item["strict_state"]=="accepted"
        if arm!="hbq":
            measures[w,arm] = dict(strict=strict, **comparator(row,arm))
            continue
        saved, original = [[(v["question_id"],v["verdict"]) for v in row[k]["verdicts"]]
                           for k in ("response","original_response")]
        ids = [q for q,_ in saved]
        if saved!=original or sorted(ids)!=sorted(r["question_ids"]) or len(ids)!=len(set(ids)):
            raise ValueError("Unmatched verdicts")
        if ids!=r["question_ids"]:
            reordered.append([w,t,key])
        for q,v in saved:
            for policy in (["projected","strict"] if strict else ["projected"]):
                bank = banks[policy,w,t]
                if q in bank:
                    raise ValueError("Duplicate question")
                bank[q] = v
    if len(packets)!=28 or len({q for _,_,ids in packets.values() for q in ids})!=219:
        raise ValueError("Different historical bank")
    if sorted(reordered)!=[[w,0,22] for w in sorted(BOOKS)]:
        raise ValueError("Unexpected reordered packets")
    if any(m["strict"] for m in measures.values()):
        raise ValueError("Unexpected strict comparator")
    compact = [measures[w,"compact"]["dimensions"] for w in BOOKS]
    if compact[0].keys()!=compact[1].keys():
        raise ValueError("Mismatched compact dimensions")
    result = dict(profile=PROFILE, reordered_packets=len(reordered), strict_comparators=0,
                  overall={k:Counter(measures[w,k]["overall"] for w in BOOKS)
                           for k in ("holistic","compact")},
                  dimension_pairs=Counter(f"{compact[0][q]}->{compact[1][q]}" for q in compact[0]))
    for policy in ("strict","projected"):
        a,b = [banks[policy,w,0] for w in BOOKS]
        result[policy] = dict(available=[len(a),len(b)], across=contrasts(a,b),
                              early_repeat=repeat(a,b,banks[policy,"pg43",1]))
    later = {}
    check = tail(copy, root, base/"narratives/pg43.txt", matched=later)
    a,b = [banks["projected",w,0] for w in BOOKS]
    result["excluding_reordered"] = contrasts(*[
        {q:v for q,v in bank.items() if q not in packets[22][2]} for bank in (a,b)])
    if (check!=json.loads(Path(__file__).with_name("tail-evidence.json").read_bytes())
            or any(a[q]!=v for q,(v,_) in later.items())):
        raise ValueError("Earlier work did not match the later comparison")
    result["projected"]["late_repeat"] = repeat(a,b,{k:y for k,(_,y) in later.items()})
    return result


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1]),Path(sys.argv[2])), indent=2,sort_keys=True))
