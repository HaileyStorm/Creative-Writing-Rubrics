"""Finite chapter-selection sensitivity on the two published six-unit reports."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "gray-blood-ch1-6" / "reports"
PINS = {
    "original": "06f7629bd64343b7a3206db261843e6a8ab051a476af9a21597fd821cb9193ac",
    "rewrite": "a65b3465a6133bbf7adf78975ddf62307559f03d786d77303167ef0bd367d8d7",
}
ALL = tuple(range(1,7))
FIELDS = ("lower","observed","upper")


def avg(values):
    values = list(values)
    return sum(values,F())/len(values)


def load(name):
    raw = (ROOT/(name+".json")).read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!=PINS[name]:
        raise ValueError("Different public report")
    r = json.loads(raw,parse_float=F)
    chapters = r["chapter_results"]
    mix = r["wip_70_30"]
    if (tuple(x["chapter"] for x in chapters)!=ALL or any(x["control_state"]!="VALID" for x in chapters)
            or (mix["whole_work_weight"],mix["chapter_weight"])!=(F(7,10),F(3,10))):
        raise ValueError("Expected six valid chapters and 70/30 profile")
    for k in FIELDS:
        local = avg(x["score"][k] for x in chapters)
        mixed = (7*r["whole_work"]["score"][k]+3*local)/10
        if max(abs(local-mix["chapter_mean"][k]),abs(mixed-mix["score"][k]))>F(1,10000):
            raise ValueError("Published aggregate differs beyond printed precision")
    return r


def delta(a,b):
    return b[0]-a[2],b[1]-a[1],b[2]-a[0]


def metrics(r, ids):
    rows = [r["chapter_results"][i-1] for i in ids]
    local = [avg(x["score"][k] for x in rows) for k in FIELDS]
    mixed = [(7*r["whole_work"]["score"][k]+3*v)/10 for k,v in zip(FIELDS,local)]
    return dict(local=local, mixed=mixed)

def summarize(deltas, ref):
    points = [v for _,v,_ in deltas]
    return dict(samples=len(points), observed_range=[float(min(points)),float(max(points))],
                mean_absolute_error=float(avg(abs(v-ref) for v in points)),
                reversed=sum(v*ref<0 for v in points), tied=points.count(0),
                spanning_zero=sum(lo<=0<=hi for lo,_,hi in deltas),
                reversed_even_at_bounds=sum(lo>0 if ref<0 else hi<0 for lo,_,hi in deltas))


def analyze():
    drafts = [load(k) for k in PINS]
    whole = delta(*[[r["whole_work"]["score"][k] for k in FIELDS] for r in drafts])
    full = {k:delta(*(metrics(r,ALL)[k] for r in drafts)) for k in ("local","mixed")}
    output = {}
    for size in range(1,7):
        sets = list(combinations(ALL,size))
        a,b = [{s:metrics(r,s) for s in sets} for r in drafts]
        entry = {}
        for name,(lo,ref,hi) in full.items():
            def compare(x,y):
                return delta(a[x][name],b[y][name])
            aligned = [compare(s,s) for s in sets]
            by_overlap = {}
            for x,y in product(sets,repeat=2):
                overlap = len(set(x).intersection(y))
                by_overlap.setdefault(overlap,[]).append(compare(x,y))
            entry[name] = dict(matched=summarize(aligned,ref),
                               independent=summarize([v for rows in by_overlap.values() for v in rows],ref),
                               by_shared_chapters={k:summarize(v,ref) for k,v in by_overlap.items() if k<size},
                               prefix=list(map(float,aligned[0])))
            if size>1:
                spaced = tuple(1+round(F(i*5,size-1)) for i in range(size))
                entry[name].update(spaced_ids=spaced,spaced=list(map(float,compare(spaced,spaced))))
        output[size] = entry
    return dict(inputs=PINS, whole=list(map(float,whole)),
                full={k:list(map(float,v)) for k,v in full.items()}, sizes=output)


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
