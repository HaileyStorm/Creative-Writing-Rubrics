"""Compute a local lexical baseline and check transfer across authorship frames."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
LEXICON = "445d363fb1f9f3e50b86d88e2f46cdc9a22b5dd8a713ce4e7be2a773d57f43c5"
CSV = "4c0442ace467845c06633d36e9b7f1afc55a6985e3e978d59005b902521d70de"
INDEX = "f1f2ce7268bfcc9b0131c810b6c1e2417d458b93f9c0826df837d0d1b31d5074"
METHODS = ("perceptual","visual","canonical","direct","words")
TOKEN = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")
FRAMES = {"nothing":230,"human":229,"AI":237}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked(path,pin):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest()==pin, "Changed input: "+path.name)
    return raw


def canonical(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False,default=str)+"\n").encode()


def predictions(args,sources):
    table = csv.DictReader(io.StringIO(checked(args.norms,LEXICON).decode("utf-8-sig")))
    norms = {r["Word"].casefold():(F(r["Minkowski3.perceptual"]),F(r["Visual.mean"])) for r in table}
    require(len(norms)==39707,"Lexicon inventory")
    panels = {}
    for name,_,size,receipts,pin,_,field in sources:
        root = (args.live if field else args.studies)/name
        prepared = (args.live/name if size==27 else root)/("prepared-v2" if size==25 else "prepared-v1")
        pred = json.loads(checked(root/("predictions-v2.private.json" if size==25 else "predictions-v1.private.json"),pin))
        require(pred["replayed_native_receipts"]==receipts and len(pred["rows"])==size,"Source coverage")
        rows = []
        for i,r in enumerate(pred["rows"],1):
            require(r["ordinal"]==i,"Source order")
            path = prepared/f"case-{i:03d}"/("poem.txt" if size==10 else "story.txt")
            text = checked(path,r["story_sha256"]).decode("utf8")
            require(len(text.split())==r["words"],"Frozen word count differs")
            tokens = TOKEN.findall(text.replace("’","'").casefold())
            hits = [norms[t] for t in tokens if t in norms]
            row = dict(ordinal=i,story_sha256=r["story_sha256"],tokens=len(tokens),matched=len(hits),
                       canonical=F(str(r["cwr"]["canonical" if field else "score"])),
                       direct=F(str(r["direct"] if field else r["direct"]["score"])),words=r["words"])
            for j,k in enumerate(("perceptual","visual")):
                row[k] = sum((x[j] for x in hits),F())/len(hits) if hits else None
            rows.append(row)
        panels[name]=rows
    return panels


def frames(path):
    by_person = defaultdict(dict)
    groups = {}
    for row in csv.DictReader(io.StringIO(checked(path,CSV).decode("utf-8-sig"),newline="")):
        person,condition,poem = row["ResponseId"],row["condition"].strip(),int(row["poem_ID"])
        require(person and groups.setdefault(person,condition)==condition and poem not in by_person[person]
                and 1<=poem<=10,"Reader identity differs")
        try:
            v = F(row["imagery"].strip())
        except (ValueError,ZeroDivisionError):
            v = F(0)
        by_person[person][poem] = int(v) if v.denominator==1 and 1<=v<=7 else 0
    require(Counter(groups.values())==FRAMES and all(len(v)==10 for v in by_person.values()),"Group membership")
    return {g:np.array([[by_person[p][i] for i in range(1,11)] for p in sorted(groups) if groups[p]==g],
                       dtype=np.int64) for g in FRAMES}


def describe(rows):
    return {"planned":len(rows),"tokens":sum(r["tokens"] for r in rows),
            "unmatched":sum(r["tokens"]-r["matched"] for r in rows),
            "matched_fraction_range":[fn(r["matched"]/r["tokens"] for r in rows) for fn in (min,max)],
            "predictions_sha256":sha256(canonical(rows)).hexdigest()}


def compare(rows,means,matrix=None):
    kept = [i for i,r in enumerate(rows) if r["matched"] and means[i] is not None]
    n = len(kept)
    require(n>=2,"Insufficient matched cases")
    i,j = np.triu_indices(n,1)
    left,right = np.array(kept)[i],np.array(kept)[j]
    def sign(x,y):
        return int(x>y)-int(x<y)
    model = np.array([[sign(rows[a][k],rows[b][k]) for a,b in zip(left,right)] for k in METHODS])
    truth = np.array([sign(means[a],means[b]) for a,b in zip(left,right)])
    strict = int(np.count_nonzero(truth))
    rng = np.random.default_rng(20261223)
    pw = rng.multinomial(n,np.full(n,1/n),4000)
    if matrix is not None:
        m = len(matrix)
        weights = rng.multinomial(m,np.full(m,1/m),4000)
        sums = weights @ matrix
        count = weights @ (matrix>0)
        directions = np.sign(sums[:,left]*count[:,right]-sums[:,right]*count[:,left])
    else:
        directions = truth
    signed = directions*pw[:,i]*pw[:,j]
    total = np.abs(signed).sum(axis=1)
    valid = total>0
    draws = .5+.5*(signed[valid]@model.T)/total[valid,None]
    methods,delta,points = {},{},{}
    for k,method in enumerate(METHODS):
        result = truth*model[k]
        agree,oppose = int(sum(result>0)),int(sum(result<0))
        ties = strict-agree-oppose
        points[method] = F(2*agree+ties,2*strict) if strict else None
        methods[method] = dict(agree=agree,oppose=oppose,ties=ties,
                               credit=float(points[method]) if strict else None)
        if k and strict:
            delta[method] = {"point":float(points["perceptual"]-points[method]),
                             "ci95":np.percentile(draws[:,0]-draws[:,k],[2.5,97.5]).tolist() if len(draws) else None}
    out = dict(common=n,strict=strict,reader_ties=len(i)-strict,methods=methods,
               undefined=int(sum(~valid)),perceptual_minus=delta)
    if matrix is not None:
        out["screen"] = "insufficient" if n!=10 or strict<30 else (
            "pass" if points["perceptual"]>=max(points["canonical"]+F(1,20),points["words"],points["direct"]) else "fail")
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("studies","live","norms","output"):
        p.add_argument("--"+key,required=True,type=Path)
    p.add_argument("--freeze",action="store_true")
    args = p.parse_args()
    path = HERE.parent/"hbq-poetry-image-components-20261223/image_components.py"
    checked(path,INDEX)
    sources = runpy.run_path(str(path))["SOURCES"]
    panels = predictions(args,sources)
    freeze = {"norms":LEXICON,"response_csv":CSV,"source_index":INDEX,
              "protocol":sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),
              "analysis":sha256(Path(__file__).read_bytes()).hexdigest(),
              "panels":{name:describe(rows) for name,rows in panels.items()}}
    if args.freeze:
        args.output.open("xb").write(canonical(freeze))
        return
    require((HERE/"freeze.json").read_bytes()==canonical(freeze),"Unmatched prediction freeze")
    report = {"freeze_sha256":sha256(canonical(freeze)).hexdigest(),"numpy":np.__version__,
              "historical":{},"framing":{}}
    for name,_,size,_,pin,rpin,field in sources:
        root = (args.live if field else args.studies)/name
        ref = json.loads(checked(root/("reference-v1.private.json" if field else "reader-means-v1.private.json"),rpin))
        require(ref["prediction_sha256" if field else "predictions_sha256"]==pin,"Wrong prediction binding")
        records = {r["ordinal"]:r for r in ref["rows" if field else "case_means"]}
        require(len(records)==size,"Reference coverage")
        means = []
        for row in panels[name]:
            r = records[row["ordinal"]]
            if not field:
                require(r["story_sha256"]==row["story_sha256"],"Wrong item binding")
            means.append(F(str(r[field] if field else r["panels"]["all_behavioral"]["mean_exact"])))
        report["historical"][name] = compare(panels[name],means)
        if size==10:
            porter,original = name,means
    for frame,matrix in frames(args.live/porter/"assessment-data.csv").items():
        counts = (matrix>0).sum(axis=0)
        observed = [F(int(s),int(c)) if c else None for s,c in zip(matrix.sum(axis=0),counts)]
        if frame=="nothing":
            require(observed==original,"No-information reference mismatch")
            continue
        report["framing"][frame] = {**compare(panels[porter],observed,matrix),
            "readers":len(matrix),"invalid":int((matrix==0).sum()),"reader_range":[int(min(counts)),int(max(counts))]}
    report["advance"] = all(g["screen"]=="pass" for g in report["framing"].values())
    with args.output.open("xb") as f:
        f.write(canonical(report))


if __name__=="__main__":
    main()
