"""Aggregate only: separate concreteness, image interaction and evidence reuse."""
import argparse
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import numpy as np

SOURCES = [
    ("chaudhuri-poetry-source-20261215", "live-chaudhuri-poetry-v2",25,50,
     "2ac0e25e51f05994005514d7ded8e1caf28eccfa448f5a5d439813f9a1a47e47",
     "820644d012289f40cf6179aa2771c97a81e42aa37e5aafbe57f51afa9a68e208","vividness_mean"),
    ("porter-machery-poetry-source-20261216","live-porter-machery-v1",10,20,
     "3678955959891c4516904ad1dce44d44cf8f2f00ce81e4daf8e318d6b1b6f7ff",
     "d54e707395eb4fa8f39406c7aa97a0d1f2ac9755f990ccdc34d942930c3f7eeb","imagery_mean"),
    ("poetry-sensory-reader-20261216","live-v1",27,81,
     "939f59370272f692ab37552877f92d1576d2d6e86cd432c7b62c2bb93d690d69",
     "ff552f4492165b0245a2725c1d2c8b904761b93a68fbd44e6e7ac3ede626df45",None),
    ("on006648-imagery-expansion-20261217","live-v1",28,56,
     "82380c962d2b3892b949ee8f77f242569016bdce2b34789b23b17b118acf7817",
     "6314498344bce861a89f67cc3c97ef3f018fbe7d901431cb31775ee150b0d1ba",None)]
LEAVES = ("image_concrete","image_relation")
METHODS = ("canonical","direct","words","confidence","concrete","relation","both")

def checked(path,pin):
    b=path.read_bytes()
    if sha256(b).hexdigest()!=pin:
        raise ValueError("Changed source: "+path.name)
    return b

def project(bank, keys):
    num=den=F()
    for key in keys:
        q=bank[key]
        if q["verdict"] in ("CANNOT_ASSESS","NOT_APPLICABLE"):
            continue
        w,c=F(str(q["weight"])),F(str(q["confidence"]))
        if w<=0 or not 0<=c<=1 or q["verdict"] not in ("YES","NO"):
            raise ValueError("Invalid leaf")
        num+=w*(c if q["verdict"]=="YES" else 1-c)
        den+=w
    return num/den if den else None

def panel(args,source):
    name,live,n,receipts,pin,rpin,field=source
    root=(args.live if field else args.studies)/name
    version=2 if n==25 else 1
    pred=json.loads(checked(root/f"predictions-v{version}.private.json",pin))
    ref=json.loads(checked(root/("reference-v1.private.json" if field else "reader-means-v1.private.json"),rpin))
    means=ref["rows" if field else "case_means"]
    if (ref["prediction_sha256" if field else "predictions_sha256"]!=pin or
            pred["replayed_native_receipts"]!=receipts or len(pred["rows"])!=n or len(means)!=n):
        raise ValueError("Inconsistent study")
    refs={r["ordinal"]:r for r in means}
    rows=[]
    for ordinal,x in enumerate(pred["rows"],1):
        if x["ordinal"]!=ordinal:
            raise ValueError("Ordinal differs")
        r=refs[ordinal]
        case=args.live/name/live/f"case-{ordinal:03d}"
        cwr=x["cwr"]
        if field:
            vpin=cwr["verdicts_sha256"]
            direct,canonical,mean=x["direct"],cwr["canonical"],r[field]
        else:
            if any(x[k]!=r[k] for k in ("item_id","story_sha256","case_id","type","block")):
                raise ValueError("Identity differs")
            marker=json.loads(checked(case/"cwr.admitted.json",cwr["admission_sha256"]))
            if marker["seal"]["score_sha256"]!=cwr["score_sha256"]:
                raise ValueError("Admission differs")
            vpin=marker["seal"]["verdicts_sha256"]
            direct,canonical,mean=x["direct"]["score"],cwr["score"],r["panels"]["all_behavioral"]["mean_exact"]
        score=json.loads(checked(case/"cwr/score.json",cwr["score_sha256"]))
        raw=checked(case/"cwr/verdicts.jsonl",vpin)
        verdicts=[json.loads(line) for line in raw.splitlines() if line.strip()]
        q={a["question_id"].split(".")[-1]:a for a in score["domains"][0]["questions"]}
        if len(q)!=6 or len(verdicts)!=6 or score["final_score"]["observed"]!=canonical:
            raise ValueError("Score differs")
        quotes={}
        for v in verdicts:
            key=v["question_id"].split(".")[-1]
            if any(v[k]!=q[key][k] for k in ("question_id","verdict","confidence")):
                raise ValueError("Score and verdict mismatch")
            quotes[key]={e["exact_quote"] for e in v["evidence"] if e.get("exact_quote")}
        a,b=(quotes[k] for k in LEAVES)
        row=dict(reader=F(str(mean)),canonical=F(str(canonical)),direct=F(str(direct)),words=x["words"],
                 confidence=project(q,q),concrete=project(q,LEAVES[:1]),relation=project(q,LEAVES[1:]),
                 both=project(q,LEAVES),states=tuple(q[k]["verdict"] for k in LEAVES),
                 counts=(len(a),len(b)),shared=bool(a&b),identical=bool(a and a==b))
        rows.append(row)
    return rows

def summarize(rows):
    pairs=[(i,j) if rows[i]["reader"]>rows[j]["reader"] else (j,i)
           for i,j in combinations(range(len(rows)),2) if rows[i]["reader"]!=rows[j]["reader"]]
    if not pairs:
        return {"cases":len(rows),"strict":0}
    i,j=np.array(pairs).T
    signed=np.array([[int(rows[a][k]>rows[b][k])-int(rows[a][k]<rows[b][k]) for a,b in pairs]
                     for k in METHODS])
    rng=np.random.default_rng(20261223)
    count=rng.multinomial(len(rows),np.full(len(rows),1/len(rows)),4000)
    weights=count[:,i]*count[:,j]
    total=weights.sum(axis=1)
    ok=total>0
    draws=.5+.5*(weights[ok]@signed.T)/total[ok,None]
    def delta(a,b):
        x,y=METHODS.index(a),METHODS.index(b)
        return {"point":float((signed[x]-signed[y]).mean()/2),
                "percentile95":np.percentile(draws[:,x]-draws[:,y],[2.5,97.5]).tolist()}
    return {"cases":len(rows),"strict":len(pairs),"reader_ties":len(rows)*(len(rows)-1)//2-len(pairs),
            "undefined":int(sum(~ok)),
            "methods":{k:{"agree":int(sum(s>0)),"oppose":int(sum(s<0)),"ties":int(sum(s==0)),
                          "credit":float(.5+.5*s.mean())} for k,s in zip(METHODS,signed)},
            "deltas":{a+"_minus_"+b:delta(a,b) for a,b in [
                ("both","concrete"),("relation","concrete"),("both","confidence"),
                ("both","direct"),("both","words"),("both","canonical")]}}

def main():
    p=argparse.ArgumentParser()
    for k in ("live","studies","output"):
        p.add_argument("--"+k,required=True,type=Path)
    args=p.parse_args()
    report={}
    for source in SOURCES:
        rows=panel(args,source)
        matched=[r for r in rows if r["concrete"] is not None and r["relation"] is not None]
        yes=[r for r in matched if r["states"]==("YES","YES")]
        def evidence(group):
            return {"n":len(group),"both_quoted":sum(all(r["counts"]) for r in group),
                    "shared_quote":sum(r["shared"] for r in group),"same_nonempty_sets":sum(r["identical"] for r in group),
                    "distinct_quote_counts":{k:dict(Counter(r["counts"][i] for r in group)) for i,k in enumerate(LEAVES)}}
        report[source[0]]={"predictions":source[4],"references":source[5],
            "verdicts":dict(Counter("/".join(r["states"]) for r in rows)),
            "all_evidence":evidence(rows),"both_yes_evidence":evidence(yes),
            "common":summarize(matched),"both_yes":summarize(yes)}
    output={"panels":report,"seed":20261223,"draws":4000,"numpy":np.__version__,
            "scope":"Retrospective; poem bootstrap per panel conditional on reader means; exact quote equality, not semantic identity.",
            "script_sha256":sha256(Path(__file__).read_bytes()).hexdigest()}
    raw=(json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with args.output.open("xb") as f:
        f.write(raw)
    print(sha256(raw).hexdigest())

if __name__=="__main__":
    main()
