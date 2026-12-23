"""PsychDepth: is the composite reader gap concentrated across writing strategies?"""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import numpy as np

METHODS = ("cwr","pds","effect","mechanics","words","profile")
QUEUE = "01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736"
INVENTORY = "8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3"
RATINGS = "7ff10ab2466e52ad9085d71cf30dde8db0b3335d6190eb517e2c45c044867c6c"
INPUTS = "ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2"
PRIOR = "466ea6ae06c6b359adab1cbb84d07913c2bbb3d6e34af96b77e606995963a122"

def read(path,pin):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError("Source differs: "+path.name)
    return raw

def load(v):
    p=v/"psychdepth-practical-20261208"
    inp=v/"psychdepth-input-extractor-20261203/inputs-v1"
    queue=json.loads(read(v/"psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json",QUEUE))
    meta={r["ordinal"]:r for r in queue["entries"]}
    records=json.loads(read(p/"verified-predictions/manifest-known-through-061.json",INVENTORY))["records"]
    selected={r["case"]:r for r in records if r["case"]>=5}
    ids={meta[n]["study_id"].encode():n for n in selected}
    if len(ids)!=51 or len(selected)!=51:
        raise ValueError("Changed study membership")
    fields={r["ordinal"]:r["fields"]["text"] for r in json.loads(read(inp/"manifest.json",INPUTS))["entries"]}
    ratings=defaultdict(dict)
    lines=read(v/"psychdepth-inputs-20261203/human_annotations.csv",RATINGS).splitlines()
    if lines[0].decode("utf-8-sig")!="participant_id,study_id,authenticity_score,empathy_score,engagement_score,emotion_provoking_score,narrative_complexity_score,human_likeness_score,story_id,premise_id,model_short,strategy":
        raise ValueError("Unexpected rating fields")
    for line in lines[1:]:
        cells=line.split(b",")
        if len(cells)!=12 or b'"' in line:
            raise ValueError("Expected unquoted source")
        if cells[1] not in ids:
            continue
        n=ids[cells[1]]
        q=meta[n]
        if [x.decode() for x in cells[8:]]!=[q[k] for k in ("story_id","premise_id","model_short","strategy")]:
            raise ValueError("Rating/prediction identity mismatch")
        dims=list(map(int,cells[2:7]))
        if cells[0] in ratings[n] or not 1<=min(dims)<=max(dims)<=5:
            raise ValueError("Duplicated or invalid rating")
        ratings[n][cells[0]]=F(sum(dims),5)
    readers=sorted(ratings[next(iter(selected))])
    groups=defaultdict(list)
    for n,record in selected.items():
        q=meta[n]
        if sorted(ratings[n])!=readers or len(readers)!=5 or q["strategy"] not in ("plan_write","writer_profile"):
            raise ValueError("Changed panel")
        pred=json.loads(read(p/f"verified-predictions/case-{n:03d}.json",record["sha256"]))
        score=json.loads(read(p/f"case-{n:03d}/cwr-run/score.json",pred["cwr_local_replay"]["score_sha256"]))
        if pred["case"]!=n:
            raise ValueError("Prediction identity differs")
        domains={r["domain_id"]:F(str(r["score"]["observed"]))/F(str(r["nominal_points"])) for r in score["domains"]}
        text=read(inp/fields[n]["relative_path"],fields[n]["UTF8_file"]["sha256"])
        groups[q["premise_id"]].append(dict(case=n,generator=q["model_short"],profile=int(q["strategy"]=="writer_profile"),
            cwr=F(pred["cwr"]),pds=F(pred["pds"]),effect=domains["effect"],mechanics=domains["mechanics"],
            words=len(re.findall(r"\w+",text.decode().casefold())),labels=[ratings[n][r] for r in readers]))
    return groups

def sign(a,b):
    return int(a>b)-int(a<b)

def evaluate(groups,include):
    grids=[]
    ties=np.zeros(len(METHODS),dtype=int)
    human_ties=pairs=0
    cases=set()
    for group in groups.values():
        points=[]
        for a,b in combinations(group,2):
            if not include(a,b):
                continue
            cases.update((a["case"],b["case"]))
            pairs+=1
            model=np.array([sign(a[m],b[m]) for m in METHODS])
            reader=np.array([sign(x,y) for x,y in zip(a["labels"],b["labels"])])
            ties+=model==0
            human_ties+=int(sum(reader==0))
            points.append(1+reader[:,None]*model[None,:])
        if points:
            grids.append(np.mean(points,axis=0)/2)
    grid=np.array(grids)
    mean=grid.mean(axis=(0,1))
    out={"premises":len(grids),"stories":len(cases),"pairs":pairs,"human_ties":human_ties,
         "model_ties":dict(zip(METHODS,ties.tolist())),"credit":dict(zip(METHODS,mean.tolist()))}
    if len(grids)>=2:
        rng=np.random.default_rng(20261223)
        g=rng.integers(len(grids),size=(10000,len(grids),1))
        r=rng.integers(5,size=(10000,1,5))
        draws=grid[g,r].mean(axis=(1,2))
        out["minus_cwr"]={}
        for k,m in enumerate(METHODS[1:],1):
            gap=grid[:,:,k].mean(axis=1)-grid[:,:,0].mean(axis=1)
            loo=(gap.sum()-gap)/(len(grids)-1)
            out["minus_cwr"][m]={"point":float(mean[k]-mean[0]),
                "ci95":np.percentile(draws[:,k]-draws[:,0],[2.5,97.5]).tolist(),
                "omit_one_premise":[float(loo.min()),float(loo.max())]}
    return out,draws

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--visual-root",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    groups=load(args.visual_root)
    estimates={name:evaluate(groups,keep) for name,keep in {
        "all":lambda a,b:True,"same":lambda a,b:a["profile"]==b["profile"],
        "different":lambda a,b:a["profile"]!=b["profile"],
        "same_strategy_different_generator":lambda a,b:a["profile"]==b["profile"] and a["generator"]!=b["generator"],
        "different_strategy_different_generator":lambda a,b:a["profile"]!=b["profile"] and a["generator"]!=b["generator"],
    }.items()}
    results={name:item[0] for name,item in estimates.items()}
    if any(r["premises"]!=10 for r in results.values()):
        raise ValueError("Paired contrasts require all ten premises on both sides")
    # Same stable premise and reader order, same resampling seed in each calculation.
    # The interaction uses paired draws rather than subtracting interval endpoints.
    change={}
    for scope,left,right in [("all","same","different"),
                             ("different_generators","same_strategy_different_generator","different_strategy_different_generator")]:
        delta=estimates[left][1]-estimates[right][1]
        c,d=results[left]["credit"],results[right]["credit"]
        change[scope]={m:{"point":(c[m]-c["cwr"])-(d[m]-d["cwr"]),
                         "ci95":np.percentile(delta[:,j]-delta[:,0],[2.5,97.5]).tolist()}
                       for j,m in enumerate(METHODS) if m in ("pds","words","effect")}
    prior=json.loads(read(args.visual_root/"psychdepth-author-pds-20261214/aggregate-v1.json",PRIOR))["equal_premise_reader_credit_exact"]
    all_result=results["all"]
    for key,old in (("cwr","cwr"),("pds","adapted_pds")):
        if abs(all_result["credit"][key]-float(F(prior[old])))>1e-12:
            raise ValueError("Historical credit differs")
    if (all_result["pairs"],all_result["human_ties"],all_result["premises"])!=(110,29,10):
        raise ValueError("Pair inventory differs")
    if results["same"]["pairs"]+results["different"]["pairs"]!=110:
        raise ValueError("Partition incomplete")
    out={"comparisons":results,"same_minus_different_in_advantage_over_cwr":change,
         "sha256":{"queue":QUEUE,"predictions":INVENTORY,"ratings":RATINGS,
         "inputs":INPUTS,"prior":PRIOR,"script":sha256(Path(__file__).read_bytes()).hexdigest()},
         "resampling":"10000 crossed premise and reader draws per comparison; seed 20261223",
         "numpy":np.__version__,"limits":"Exposed 51-story development subset; differences are not causal. No new reader labels or model calls."}
    raw=(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    with args.output.open("xb") as f:
        f.write(raw)
    print(sha256(raw).hexdigest())

if __name__=="__main__":
    main()
