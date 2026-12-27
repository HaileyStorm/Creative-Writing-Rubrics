"""Recount passage overlap from retained projected evidence, not native re-admission."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import sys

from admission import read


def spans(record, certificate, source, counts, raw):
    values = record["response"]["verdicts"]
    locations = [set() for _ in values]
    for quote in certificate["quotes"]:
        key,i,field,j,name = quote["field_path"]
        if ((key,field,name) != ("verdicts","evidence","exact_quote") or
                values[i][field][j][name] != quote["exact_source_quote"]):
            raise ValueError("Quote does not match projection")
        if len(quote["locations"]) != 1:
            counts["not_unique"] += 1
            continue
        loc, = quote["locations"]
        if loc["source_id"] != "available":
            counts["context"] += 1
            continue
        start,end = loc["source_utf8_byte"]
        if (loc["source_sha256"] != source or not 0 <= start < end <= len(raw)
                or raw[start:end] != quote["exact_source_quote"].encode()
                or sha256(raw[start:end]).hexdigest() != loc["span_sha256"]):
            raise ValueError("Wrong work")
        counts["unique"] += 1
        locations[i].add(tuple(loc["source_utf8_byte"]))
    return locations


def relation(a,b):
    if not a or not b:
        return "first_only" if a else "later_only" if b else "neither"
    if a & b:
        return "same_span"
    if any(max(i,k)<min(j,l) for i,j in a for k,l in b):
        return "overlap"
    return "disjoint"


def analyze(copy, prefix, narrative, *, matched=None):
    raw = narrative.read_bytes()
    shared_no = Counter()
    citations = [dict(),dict()]
    root = copy/"checkout"
    report = read(root/"longform-repeat-agreement1298/execution001/report.json",
                  "3794abc5e80501a9d68c31261fc7b3c89b59eb614c3e26eb72c9c5e9b9935ac5")
    new = root/"longform-descendant1261/execution001"
    entries = read(new/"report.json","6d4ce54f6901eeb231b4824d22a4855bc31a4c3d5db97f76fc91d2c6d6264d81")["entries"]
    old = read(prefix/"private/ledger.json","de1f9ea1c66a739a2443e0659ac04f3249afa95b4fb5eaa401ef72e7d31f8fdd")
    totals, quotes = defaultdict(Counter), [Counter(),Counter()]
    questions, works = set(),set()
    for pair in report["pairs"]:
        a, = [v for v in old if v["request_sha256"]==pair["old_request_sha256"]]
        n,e = next((i,x) for i,x in enumerate(entries,1) if x.get("projection")==pair["projection"])
        folder = new/f"{n:02}-{e['endpoint_ordinal']:04}"
        b = read(folder/"projection.json",e["projection"]["sha256"])
        c = read(folder/"certificate.json",e["certificate"]["sha256"])
        if (not e["saved_native_and_request_bindings_verified"] or not e["no_resend"]
                or e["after_state"]!="accepted" or not c["canonical_projection_accepted"]
                or b["certificate"]!=e["certificate"] or b["new_vote"] or not b["same_saved_attempt"]
                or a["new_votes"] or not a["no_resend"]):
            raise ValueError("Qualification changed")
        source = a["source_commitments"]["available"]["sha256"]
        works.add(source)
        if source!=c["source_commitments"]["available"]["sha256"] or source!=sha256(raw).hexdigest():
            raise ValueError("Different source")
        left = spans(a,a["certificate"],source,quotes[0],raw)
        right = spans(b,c["certificate"],source,quotes[1],raw)
        if len(left)!=pair["leaves"]:
            raise ValueError("Packet size changed")
        for x,y,v,w in zip(left,right,a["response"]["verdicts"],b["response"]["verdicts"],strict=True):
            q = v["question_id"]
            if q!=w["question_id"] or q in questions:
                raise ValueError("Unmatched or repeated question")
            questions.add(q)
            citations[0][q] = v["verdict"],x
            citations[1][q] = w["verdict"],y
            if v["verdict"] == w["verdict"] == "NO":
                shared_no.update(x & y)
            totals[v["verdict"]+"->"+w["verdict"]][relation(x,y)] += 1
    expected = {x["left"]+"->"+x["right"]:x["count"] for x in report["four_state_transitions"] if x["count"]}
    if len(works)!=1 or len(questions)!=139 or expected!={k:v.total() for k,v in totals.items()}:
        raise ValueError("Historical comparison differs")
    def links(rows):
        return {(q,k) for q,(s,x) in rows.items() if s=="NO"
                for k,(t,y) in rows.items() if t=="YES"
                if any(2*(min(b,d)-max(a,c)) >= max(b,d)-min(a,c) for a,b in x for c,d in y)}
    first, later = map(links,citations)
    if matched is not None:
        matched.update({q:(citations[0][q][0],citations[1][q][0]) for q in questions})
    return dict(packets=len(report["pairs"]),matched=len(questions),quotes=quotes,transitions=totals,
                linked_no=[len({q for q,_ in z}) for z in (first,later)],
                no_yes_links=[len(first),len(later)], repeated_links=len(first & later),
                no_shared_spans=len(shared_no),no_shared_uses=shared_no.total(),
                most_questions_per_shared_no_span=max(shared_no.values(),default=0))


if __name__ == "__main__":
    print(json.dumps(analyze(*map(Path,sys.argv[1:])),sort_keys=True,indent=2))
