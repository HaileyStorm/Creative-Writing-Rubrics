"""Compare where the first full-text readings located dependency evidence."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import json
import sys

from access import CONTRACT, HANDOFF, PROFILE, citations, excerpts, load, read, sha256


def material(root):
    cases, banks = load(root)
    base = root.parent / "judging-frozen-001"
    handoff = read(base/"source-index/agent-handoff.json", HANDOFF)
    sources = {s["file"]:s for s in handoff["sources"]}
    p = read(root/"profile.json", PROFILE)
    ledger = {r["request_sha256"]:r for r in read(root/"private/ledger.json", p["private_ledger_sha256"])}
    rows = {}
    for item in read(root/"private/inventory.json", p["inventory_sha256"]):
        r = item["request"]
        if r["contract"]==CONTRACT and r["endpoint"]=="sol" and item["state"]=="accepted":
            key = (r["work_id"],r["case_id"]),r["context_arm"],r["repeat"],r["arm"]
            rows[key] = ledger[r["request_sha256"]]

    def source(row):
        meta = row["source_commitments"]["available"]
        raw = (base/meta["path"]).read_bytes()
        if sha256(raw).hexdigest()!=meta["sha256"]:
            raise ValueError("Source changed")
        return raw

    for c in handoff["case_proposals"]:
        case = (Path(c["source"]).stem, c["id"])
        if case not in cases:
            raise ValueError("Unmatched case")
        meta = sources[c["source"]]
        offset = meta["narrative_char"][0]
        raw = source(rows[case,"raw_full",0,"hbq"])
        if sha256(raw).hexdigest()!=meta["narrative_sha256_utf8"]:
            raise ValueError("Wrong narrative")
        text = raw.decode()
        short = source(rows[case,"anchored_map",0,"hbq"]).decode()
        windows = [(i,j) for _,_,i,j in excerpts(short,text,offset)]
        if [[i+offset,j+offset] for i,j in windows] != c["context_windows_char"]:
            raise ValueError("Different map windows")
        regions = []
        for i,j in windows:
            if regions and i == regions[-1][1]:
                regions[-1] = (regions[-1][0],j)
            else:
                regions.append((i,j))
        anchors = [[] for _ in regions]
        for a in meta["anchors"]:
            if a["id"] not in c["anchors"]:
                continue
            i,j = (v-offset for v in a["char"])
            if text[i:j]!=a["quote"]:
                raise ValueError("Anchor changed")
            k, = [k for k,(x,y) in enumerate(regions) if x<=i<j<=y]
            anchors[k].append((i,j))
        if sum(map(len,anchors))!=len(c["anchors"]) or not all(anchors):
            raise ValueError("Unmatched anchor")
        panels = {}
        for arm in ("hbq","holistic"):
            key = case,"raw_full",0,arm
            if source(rows[key])!=raw or key not in banks["projected"]:
                raise ValueError("Unmatched first reading")
            quotes = citations(rows[key],raw)
            groups = []
            for k in range(3 if arm=="hbq" else 1):
                spans = set()
                for hits in quotes[k]:
                    span, = hits
                    spans.add(span)
                groups.append(spans)
            panels[arm] = (groups, key in banks["strict"])
        yield regions,anchors,panels,windows


def measure(groups, ends):
    def reaches(span, side):
        i,j = span
        return any(2*(min(j,y)-max(i,x)) >= min(j-i,y-x) for x,y in side)

    def both(spans):
        return all(any(reaches(span,side) for span in spans) for side in ends)

    pool = set.union(*groups)
    pairs = list(combinations(pool,2))
    return dict(distinct_spans=len(pool), both=int(both(pool)), individual=sum(map(both,groups)),
                groups=len(groups), pairs=len(pairs), covering_pairs=sum(map(both,pairs)))


def summarize(rows):
    counts = Counter()
    chances = []
    for r in rows:
        counts.update(r)
        if r["pairs"]:
            chances.append(Fraction(r["covering_pairs"],r["pairs"]))
    return dict(cases=len(rows), **counts, eligible=len(chances),
                equal_case_two_quote_rate=float(sum(chances)/len(chances)) if chances else None)


def analyze(root):
    cases = list(material(root))
    distant = [c for c in cases if len(c[0])==2]
    if len(cases)!=6 or len(distant)!=5:
        raise ValueError("Unexpected separation")
    result = dict(profile=PROFILE, handoff=HANDOFF, anchor_count=sum(sum(map(len,a)) for _,a,_,_ in cases),
                  single_region=len(cases)-len(distant))
    eligible = [all(len(set.union(*p[arm][0]))>=2 for arm in p) for _,_,p,_ in distant]
    retained = [measure([g],a) for _,a,p,windows in distant for g in p["hbq"][0]
                if g and all(any(lo<=i<j<=hi for lo,hi in windows) for i,j in g)]
    result["fully_retained_hbq"] = dict(answers=len(retained), both=sum(r["both"] for r in retained))
    for name,index in (("regions",0),("anchors",1)):
        data = {}
        rates = {}
        for arm in ("hbq","holistic"):
            rows = [measure(p[arm][0], a if index else [[x] for x in w])
                    for w,a,p,_ in distant]
            data[arm] = dict(projected=summarize(rows),
                             common=summarize([r for r,ok in zip(rows,eligible) if ok]),
                             strict=summarize([r for r,c in zip(rows,distant) if c[2][arm][1]]))
            rates[arm] = [Fraction(r["covering_pairs"],r["pairs"]) for r,ok in zip(rows,eligible) if ok]
        gaps = [a-b for a,b in zip(rates["hbq"],rates["holistic"],strict=True)]
        omitted = [float((sum(gaps)-v)/(len(gaps)-1)) for v in gaps]
        data["two_quote_hbq_minus_holistic"] = dict(mean=float(sum(gaps)/len(gaps)),
                                                   omit_case=[min(omitted),max(omitted)])
        result[name] = data
    return result


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), indent=2, sort_keys=True))
