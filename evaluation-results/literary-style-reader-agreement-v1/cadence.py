"""Local reader-style comparison. Emit only aggregate counts and sensitivities."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
import zipfile

import numpy as np
from corpus3_char_trigram_baseline_v1 import vector

HERE = Path(__file__).resolve().parent
MARKS = {c:k for k,cs in {"comma":",","pause":":;","stop":".?!",
                          "dash":"—–","line":"\n"}.items() for c in cs}
METHODS = ("cadence","boundary","size","flat","trigram","jaccard","length","first","second","tie")


def checked(path,pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError("Source changed")
    return raw


def bin_size(n):
    return sum(n>=cut for cut in (1,4,8,16))


def profile(text):
    sizes = Counter()
    count = 0
    for t in re.findall(r"\w+(?:['’]\w+)*|[,;:.?!—–\n]",text.casefold().replace("\r\n","\n").replace("\r","\n")):
        if t in MARKS:
            sizes[MARKS[t],bin_size(count)] += 1
            count = 0
        else:
            count += 1
    if count:
        sizes["end",bin_size(count)] += 1
    return sizes


@lru_cache(None)
def features(text):
    counts = profile(text)
    marks = Counter()
    bins = Counter()
    for (mark,size),n in counts.items():
        marks[mark] += n
        bins[size] += n
    words = re.findall(r"\w+",text.casefold())
    return (counts,marks,bins,profile(re.sub(r"[\r\n]"," ",text)),vector(text)),set(words),len(words)


def cosine2(x,y):
    return F(sum(n*y[k] for k,n in x.items())**2,
             sum(n*n for n in x.values())*sum(n*n for n in y.values()))


@lru_cache(None)
def similarity(a,b):
    x,u,n = features(a)
    y,v,m = features(b)
    return [cosine2(i,j) for i,j in zip(x,y,strict=True)]+[F(len(u&v),len(u|v)),-abs(n-m)]


def choose(a,b,c):
    orders = [(x>y)-(x<y) for x,y in zip(similarity(a,b),similarity(a,c),strict=True)]
    return np.array(orders+[1,-1,0])

def load(root):
    data = checked(root/"excerpts-corpus-3.csv","1413d9f643326a5fd663d44dae24269cafbdc4969949d205cc59f0b6026fe4d5")
    texts = {r[2] for r in csv.reader(io.StringIO(data.decode("utf-8-sig"),newline=""))}
    archive = checked(root/"cleaned-corpus-3.zip","53acb993f7fbe507646a35bd302c41a82d5f18b0058898792869e4f19e84b4f3")
    triples,votes = {},defaultdict(list)
    with zipfile.ZipFile(io.BytesIO(archive)) as z,z.open(z.namelist()[0]) as f:
        for r in csv.reader(io.TextIOWrapper(f,encoding="utf-8-sig",newline="")):
            if r[2].casefold()=="true":
                continue
            tri = tuple(r[31:34])
            if not set(tri)<=texts or triples.setdefault(r[0],tri)!=tri:
                raise ValueError("Triplet mismatch")
            votes[r[0]].append({"2":1,"3":-1}[r[19].strip()])
    if (len(texts),len(triples),sum(map(len,votes.values())))!=(56,1680,11090):
        raise ValueError("Reader set changed")
    return [(tri,votes[k]) for k,tri in triples.items()]


def invented():
    raw = (HERE.parent/"hbq-voice-preservation-v1/texts.json").read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!="c214da09dc9a2605df87e8f168f2f789539fd8ace0c5ac8663fff492d2ae07e3":
        raise ValueError("Invented examples changed")
    rows = []
    for i,c in enumerate(json.loads(raw)):
        for k in ("line","rewrite"):
            a = c["original"].replace("@",c["line"])
            b,d = [c[s].replace("@",c[k]) for s in ("kept","lost")]
            # Balance presentation without altering the lexical predictions.
            rows.append(-choose(a,d,b) if (i%2)==(k=="line") else choose(a,b,d))
    return np.array(rows)

def analyze(root):
    rows = load(root)
    orders = np.array([choose(*tri) for tri,_ in rows])
    sizes = np.array([len(v) for _,v in rows])
    total = np.array([sum(v) for _,v in rows])
    credits = .5+.5*orders*(total/sizes)[:,None]
    anchors = defaultdict(list)
    for i,((a,_,_),_) in enumerate(rows):
        anchors[a].append(i)
    if len(anchors)!=56 or set(map(len,anchors.values()))!={30}:
        raise ValueError("Different anchor support")
    grid = np.array([credits[anchors[a]].mean(axis=0) for a in sorted(anchors)])
    samples = np.random.default_rng(20261210).multinomial(56,np.full(56,1/56),10000)
    estimates = np.vstack((grid.mean(axis=0),samples@grid/56))
    def interval(v):
        return [float(v[0]),*np.percentile(v[1:],[2.5,97.5]).tolist()]
    examples = invented()
    out = {}
    for k,x,z,e in zip(METHODS,orders.T,estimates.T,examples.T,strict=True):
        majority = (x*np.sign(total))[total!=0]
        out[k] = dict(credit=interval(z),cadence_minus=interval(estimates[:,0]-z),
                      first=int((x>0).sum()),second=int((x<0).sum()),ties=int((x==0).sum()),
                      pooled=float(np.average(.5+.5*x*total/sizes,weights=sizes)),
                      majority=float(.5+.5*majority.mean()),invented_right=int((e>0).sum()),
                      invented_tied=int((e==0).sum()))
    a,b = orders[:,0],orders[:,3]
    opposed = a*orders[:,5]<0
    passed = (out["cadence"]["credit"][0]>=.55 and out["cadence"]["invented_right"]>=8
              and all(out[k]["cadence_minus"][1]>0 for k in ("trigram","jaccard","first","second")))
    return dict(methods=out,triplets=len(rows),reader_ties=int((total==0).sum()),choices=int(sizes.sum()),
                opposite_jaccard=int(opposed.sum()),cadence_on_opposite=float(credits[opposed,0].mean()),
                line_breaks=dict(reversed=int((a*b<0).sum()),stable=int((a*b>0).sum()),
                                 tied_both=int(((a==0)&(b==0)).sum()),tied_once=int(((a==0)^(b==0)).sum())),
                screen=bool(passed))


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1])),sort_keys=True,indent=2,allow_nan=False))
