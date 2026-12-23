"""Transport the two fixed PsychDepth facet rules to previously exposed Dryad DEV30."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"psychdepth-strategy-20261223"))
from facets import FACETS

PINS = dict(replay="fc70eb43be0608e787eeb877b0d42bb81cc08efe47646c8759f69c5f3c57613f",
            panel="cbfc8eea8c5855b1e3cd0c30e5c14c3d53db42869ade3faf6e3b84b99c6f7b6c",
            manifest="d95ccf315193a77575259fdedd280984442c62148f9917da6157cc57701f712e")


def checked(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError("Private input changed")
    return raw


def vectors(values, weights):
    # Twice the centered midrank, including ties and bootstrap multiplicities.
    order = np.array([[int(a>b)-int(a<b) for b in values] for a in values])
    ranks = (weights @ order.T)*np.sqrt(weights)
    norm = np.linalg.norm(ranks,axis=1,keepdims=True)
    return ranks/np.where(norm==0,np.nan,norm)


def main(replay, root):
    records = json.loads(checked(replay,PINS["replay"]))["endpoint_sol_rows"]
    dev = {r["pass_id"]:r for r in records if r["partition"]=="DEV"}
    panel = json.loads(checked(root/"dryad-sol-dev30-328/private-panel.json",PINS["panel"]))
    base = root/"dryad-matched416"
    manifest = json.loads(checked(base/"manifest.json",PINS["manifest"]))
    stories = {r["original_pass_id"]:r for r in manifest["scientific_condition"]["cohort"]}
    if set(dev)!=set(stories) or set(dev)!={r["pass_id"] for r in panel} or len(dev)!=30 or len(panel)!=30:
        raise ValueError("Panel mismatch")
    scores = dict(cwr=[],characters=[],balanced=[],weakest=[])
    coverage = {m:Counter() for m in FACETS}
    sources = Counter()
    for row in panel:
        r = dev[row["pass_id"]]
        if row["score"]!=r["score"] or row["opaque_story_id"]!=r["original_opaque_story_id"]:
            raise ValueError("Wrong target")
        sources.update(c["source_class"] for c in r["request_commitments"])
        bank = {q["question_id"]:q["verdict"] for q in r["canonical_verdicts"]}
        values = []
        for module,leaves in FACETS.items():
            states = Counter(bank[module+"."+k] for k in leaves)
            coverage[module].update(states)
            values.append(F(states["YES"],states["YES"]+states["NO"]))
        scores["balanced"].append(sum(values)/3)
        scores["weakest"].append(min(values))
        scores["cwr"].append(row["score"])
        story = stories[row["pass_id"]]
        text = checked(base/"inputs"/(story["id"]+".txt"),story["source_sha256"])
        scores["characters"].append(len(text.decode("utf8")))
    weights = np.vstack((np.ones(30,dtype=int),np.random.default_rng(20261223).multinomial(30,np.full(30,1/30),10000)))
    projections = {k:vectors(v,weights) for k,v in scores.items()}
    distributions = {}
    for k,v in scores.items():
        out = dict(distinct=len(set(v)),ties=sum(n*(n-1)//2 for n in Counter(v).values()))
        if k!="characters":
            high = 100 if k=="cwr" else 1
            out.update(floor=v.count(0),ceiling=v.count(high),near_floor=sum(10*x<=high for x in v),
                       near_ceiling=sum(10*x>=9*high for x in v))
        distributions[k]=out
    axes = {}
    for axis in ("well_written","enjoyed"):
        target = vectors([F(**r["axis_means"][axis]) for r in panel],weights)
        rho = {k:(v*target).sum(axis=1) for k,v in projections.items()}
        def report(x):
            missing = int(sum(~np.isfinite(x[1:])))
            return dict(point=float(x[0]),undefined=missing,
                        interval=None if missing else np.quantile(x[1:],[.025,.975]).tolist())
        axes[axis] = {k:report(v) for k,v in rho.items()}
        for k in ("balanced","weakest"):
            for control in ("cwr","characters"):
                axes[axis][k+"_minus_"+control]=report(rho[k]-rho[control])
    print(json.dumps(dict(inputs=PINS,facets=FACETS,stories=30,draws=10000,seed=20261223,
                          requests=sources,coverage=coverage,distributions=distributions,axes=axes),
                     sort_keys=True,indent=2,allow_nan=False))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
