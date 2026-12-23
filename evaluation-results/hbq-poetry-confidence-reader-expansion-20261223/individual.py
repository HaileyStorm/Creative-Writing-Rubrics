"""Post-hoc crossed reader x poem analysis, including resampled leave-one-reader-out peers."""
import argparse
from hashlib import sha256
import sys
from fractions import Fraction
from pathlib import Path
import runpy
import numpy as np

SEED = 20261223
DRAWS = 4000
METHODS = ("canonical","confidence","direct","words","direct_then_confidence","peers")
PANELS = ("poetry-sensory-reader-20261216","on006648-imagery-expansion-20261217")

def interval(x):
    good = x[1:][np.isfinite(x[1:])]
    return {"point":float(x[0]),"undefined":DRAWS-len(good),
            "percentile95":np.percentile(good,[2.5,97.5]).tolist() if len(good) else None}

def measure(rows, reader_weights, rng, readers):
    n = len(rows)
    values = np.array([[r["ratings"].get(p,0) for r in rows] for p in sorted(readers)],dtype=np.int32)
    for row,v in zip(rows,values.T,strict=True):
        if Fraction(int(v.sum()),int(np.count_nonzero(v)))!=row["reader"]:
            raise ValueError("Reader mean mismatch")
    i,j = np.triu_indices(n,1)
    valid = ((values[:,i]>0)&(values[:,j]>0)).astype(np.int32)
    gap = (values[:,i]-values[:,j])*valid
    truth = np.sign(gap)
    strict = truth!=0
    if valid.sum(axis=0).min()<3:
        raise ValueError("Insufficient peer support")
    fixed = np.array([[int(rows[a][m]>rows[b][m])-int(rows[a][m]<rows[b][m])
                        for a,b in zip(i,j)] for m in METHODS[:-1]],dtype=np.int32)
    poem_weights = np.vstack([np.ones(n,dtype=np.int32),rng.multinomial(n,np.full(n,1/n),DRAWS)]).astype(np.int32)
    credits = []
    for start in range(0,DRAWS+1,64):
        rw = reader_weights[start:start+64]
        pw = poem_weights[start:start+64]
        pair = pw[:,i]*pw[:,j]
        # Subtract all copies of the focal identity. Exclude unsupported slots for all methods.
        peers = (rw @ gap)[:,None,:]-rw[:,:,None]*gap
        available = ((rw>0).astype(np.int32) @ valid)[:,None,:]-valid
        use = (available>=2)&strict
        weights = use*pair[:,None,:]
        denom = weights.sum(axis=2)
        signed = weights*truth
        model = signed @ fixed.T
        peer = (signed*np.sign(peers)).sum(axis=2)
        margins = np.concatenate((model,peer[:,:,None]),axis=2)
        reader = rw*(denom>0)
        with np.errstate(invalid="ignore"):
            credits.append(.5+.5*((margins/np.maximum(denom,1)[:,:,None])*reader[:,:,None]).sum(axis=1)/reader.sum(axis=1)[:,None])
        if start==0:
            observed = np.concatenate((fixed[:,None,:]*truth,(truth*np.sign(peers[0]))[None,:,:]))
            pooled = {}
            for m,status in zip(METHODS,observed,strict=True):
                a,t,b = (int((status[strict]==k).sum()) for k in (1,0,-1))
                pooled[m] = {"agree":a,"ties":t,"oppose":b,"credit":(a+t/2)/(a+t+b)}
            first = margins[0]
            # Each sign compares the same strict slots for one reader.
            wins = first[:,1]-first[:,2]
            counts = [int(((wins*k>0) if k else (wins==0))[denom[0]>0].sum()) for k in (1,0,-1)]
    scores = np.vstack(credits)
    return {"poems":n,"possible":int(valid.size),"missing":int((valid==0).sum()),
            "reader_ties":int((valid*(gap==0)).sum()),"strict":int(strict.sum()),
            "peer_range":[int(valid.sum(axis=0).min()-1),int(valid.sum(axis=0).max()-1)],
            "confidence_vs_direct_reader_wins_ties_losses":counts,"pooled":pooled,
            "equal_reader":{m:interval(scores[:,k]) for k,m in enumerate(METHODS)},
            "confidence_minus":{m:interval(scores[:,1]-scores[:,k]) for k,m in enumerate(METHODS) if k!=1},
            "tie_break_minus_direct":interval(scores[:,4]-scores[:,2])}, scores

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--studies",type=Path,required=True)
    parser.add_argument("--live",type=Path,required=True)
    parser.add_argument("--adapters",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    adapters=args.adapters.resolve(strict=True)
    for name,pin in {
        "freeze.py":"36e84314afddcce330264dd130c1490b46440cf0dcfff93ec5ef424ad1cb733e",
        "project_references.py":"1d369576eb4a250e26651c5b476a5437951396ac284d9b3cdd19bd1568373bf3",
    }.items():
        if sha256((adapters/name).read_bytes()).hexdigest()!=pin:
            raise ValueError("Changed private adapter: "+name)
    sys.path.insert(0,str(adapters))
    from freeze import save, load, read, digest, VIS
    from project_references import BEHAVIORAL, project_selected
    if args.live.resolve()!=VIS.resolve():
        raise ValueError("Expected the retained reader acquisition root")
    source=Path("evaluation-results/hbq-poetry-confidence-scoring-step-20261221/analyze.py")
    read(source,"1abc743dc06ef0988cc9d23fdf96a96766bed6fd08f7baf5e0f39a040f41795f")
    old=runpy.run_path(str(source))
    rng=np.random.default_rng(SEED)
    rw=np.vstack([np.ones(51),rng.multinomial(51,np.full(51,1/51),DRAWS)]).astype(np.int32)
    results={}
    contrasts=[]
    used=set()
    for folder,spec in zip(PANELS,old["PANELS"],strict=True):
        root=args.studies/folder
        rows=old["load_panel"](root,args.live/folder/"live-v1",spec)
        cases=load(root/"predictions-v1.private.json",spec["predictions_sha256"])["rows"]
        ids={c["item_id"] for c in cases}
        if len(ids)!=spec["cases"] or used & ids:
            raise ValueError("Study membership mismatch")
        used.update(ids)
        projected,_,_,_=project_selected({"cases":cases},ids)
        for row,p in zip(rows,projected,strict=True):
            row["ratings"]=p["panels"]["all_behavioral"]["ratings_by_reader"]
            row["direct_then_confidence"]=(row["direct"],row["confidence"])
        report,scores=measure(rows,rw,rng,BEHAVIORAL)
        results[spec["name"]]={**report,"predictions_sha256":spec["predictions_sha256"],
                              "reference_sha256":spec["references_sha256"]}
        contrasts.append(scores[:,1]-scores[:,2])
    result={"panels":results,"change_in_confidence_minus_direct_28_vs_27":interval(contrasts[1]-contrasts[0]),
            "seed":SEED,"draws":DRAWS,"numpy":np.__version__,"script_sha256":digest(Path(__file__).read_bytes()),
            "source_sha256":digest(source.read_bytes()),"projector_sha256":digest((adapters/"project_references.py").read_bytes()),
            "scope":"Post-hoc development; same reader draws across panels, independent poem draws; peer means recomputed excluding all focal copies."}
    print(save(args.output,result))

if __name__=="__main__":
    main()
