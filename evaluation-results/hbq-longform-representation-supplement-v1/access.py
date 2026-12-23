"""Evidence access by representation, using saved source addresses and decisions."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from admission import CONTRACT, PROFILE, read
from cross_arm import load

HANDOFF = "a2fc9099f4e23b9138189fc5d5c97057db01e3c44e8dd58f218caa4f21c7b8e9"


def excerpts(text, original, offset):
    """Map character ranges of verbatim excerpts to narrative-relative ranges."""
    body, annotations = text.split("\nPROPOSED AGENT ANNOTATIONS (not an interpretation oracle)\n")
    headers = list(re.finditer(r"\nSOURCE CHAR \[(\d+),(\d+)\)\n", body))
    if not headers or not annotations:
        raise ValueError("Missing excerpt boundaries")
    ranges = []
    for h in headers:
        a, b = (int(x)-offset for x in h.groups())
        start, end = h.end(), h.end()+b-a
        if not 0 <= a < b <= len(original) or body[start:end] != original[a:b]:
            raise ValueError("Excerpt differs from original")
        ranges.append((start, end, a, b))
    return ranges


def citations(row, raw):
    out = defaultdict(list)
    for q in row["certificate"]["quotes"]:
        field = row["original_response"]
        for k in q["field_path"]:
            field = field[k]
        if field != q["native_quote"] or not q["locations"]:
            raise ValueError("Unbound quote")
        spans = []
        for loc in q["locations"]:
            if loc["source_id"] != "available":
                raise ValueError("Expected representation evidence")
            a,b = loc["source_utf8_byte"]
            i,j = loc["source_char"]
            quote = raw[a:b]
            if (sha256(quote).hexdigest()!=loc["span_sha256"] or quote.decode()!=q["exact_source_quote"]
                    or quote.decode()!=raw.decode()[i:j] or loc["source_sha256"]!=sha256(raw).hexdigest()):
                raise ValueError("Citation mismatch")
            spans.append((i,j))
        key = q["field_path"][1] if q["field_path"][0]=="verdicts" else 0
        out[key].append(spans)
    return out

def overlaps(i, j, windows, spans):
    """At least half of the shorter quote must be shared, in source coordinates."""
    for x,y,lo,_ in windows:
        if x <= i < j <= y:
            a,b = i-x+lo, j-x+lo
            return any(2*(min(b,end)-max(a,start)) >= min(b-a,end-start) for start,end in spans)
    return False


def measure(root):
    cases, banks = load(root)
    base = root.parent/"judging-frozen-001"
    p = read(root/"profile.json",PROFILE)
    handoff = read(base/"source-index/agent-handoff.json",HANDOFF)
    sources = {Path(s["file"]).stem:s for s in handoff["sources"]}
    ledger = {r["request_sha256"]:r for r in read(root/"private/ledger.json",p["private_ledger_sha256"])}
    rows = {}
    for item in read(root/"private/inventory.json",p["inventory_sha256"]):
        r = item["request"]
        if r["contract"]==CONTRACT and r["endpoint"]=="sol" and item["state"]=="accepted":
            rows[(r["work_id"],r["case_id"]),r["context_arm"],r["repeat"],r["arm"]] = ledger[r["request_sha256"]]

    def source(key):
        meta = rows[key]["source_commitments"]["available"]
        raw = (base/meta["path"]).read_bytes()
        if sha256(raw).hexdigest()!=meta["sha256"]:
            raise ValueError("Representation changed")
        return raw

    results = {}
    for policy, bank in banks.items():
        for arm in ("hbq","holistic"):
            for mode in ("anchored_map","summary_only"):
                c = Counter()
                for case in sorted(cases):
                    for t in range(3):
                        a,b = [(case,ctx,t,arm) for ctx in ("raw_full",mode)]
                        if a not in bank or b not in bank:
                            continue
                        left, right = bank[a][0], bank[b][0]
                        c["matched"] += 1
                        if arm=="holistic" and (left is None or right is None):
                            c["without_two_ratings"] += 1
                            continue
                        raw = source(a)
                        meta = sources[case[0]]
                        if sha256(raw).hexdigest()!=meta["narrative_sha256_utf8"]:
                            raise ValueError("Wrong narrative")
                        target = source(b)
                        original, short = raw.decode(), target.decode()
                        windows = excerpts(short,original,meta["narrative_char"][0]) if mode=="anchored_map" else []
                        evidence = citations(rows[a],raw)
                        if arm=="hbq":
                            ids = [x["question_id"] for x in rows[a]["original_response"]["verdicts"]]
                            short_ids = [x["question_id"] for x in rows[b]["original_response"]["verdicts"]]
                            if set(ids)!=set(right) or set(right.values())!={"CANNOT_ASSESS"}:
                                raise ValueError("Changed comparison")
                        else:
                            ids = [None]
                            short_ids = ids
                        cited = citations(rows[b],target) if windows else {}
                        for k,qid in enumerate(ids):
                            state = left[qid] if qid else "rating"
                            hits = []
                            for locations in evidence[k]:
                                (i,j), = locations
                                hit = (any(lo<=i<j<=hi for _,_,lo,hi in windows) if windows
                                       else original[i:j] in short)
                                hits.append(hit)
                                c["raw_quotes"] += 1
                                c["retained_quotes"] += int(hit)
                            label = ("uncited" if not hits else "all" if all(hits)
                                     else "some" if any(hits) else "none")
                            c[state+"_"+label] += 1
                            if windows and any(hits):
                                # Count only quotes whose possible locations all overlap a
                                # retained original citation, then allow ambiguous matches.
                                spans = [locs[0] for locs,hit in zip(evidence[k],hits) if hit]
                                overlap = []
                                for locations in cited[short_ids.index(qid)]:
                                    overlap.append([overlaps(i,j,windows,spans) for i,j in locations])
                                if any(all(z) for z in overlap):
                                    c[label+"_certain_overlap"] += 1
                                elif any(any(z) for z in overlap):
                                    c[label+"_possible_overlap"] += 1
                                else:
                                    c[label+"_no_overlap"] += 1
                            if arm=="holistic":
                                c[label+("_unchanged" if left==right else "_changed")] += 1
                        if arm=="holistic" and windows:
                            for locations in cited[0]:
                                inside = [any(x<=i<j<=y for x,y,_,_ in windows) for i,j in locations]
                                c["excerpt_only" if all(inside) else "multiple_types" if any(inside)
                                  else "outside_excerpt"] += 1
                results[policy+"_"+arm+"_"+mode] = c
    return dict(profile=PROFILE, handoff=HANDOFF, comparisons=results)


if __name__=="__main__":
    print(json.dumps(measure(Path(sys.argv[1])), indent=2, sort_keys=True))
