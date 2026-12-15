"""Recount the direct-first/full-projection tie-break without score replay."""
import hashlib,json
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path

root=Path(__file__).resolve().parent;v=root.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(path,pin):
    raw=path.read_bytes()
    if sha(raw)!=pin:raise ValueError('Changed source')
    return json.loads(raw)
prior=read(root/'aggregate-v1.json','3190c3c839ec6af33c762041ec695ee2b768e665b18a5eb1bbb8bbe63bac3550')['results']
specs=[('cohesentia','cohesentia-reserve-20261215','4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6','81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652'),
       ('plotguided','plotguided-confirmation-20261215','9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173','ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591')]
groups=defaultdict(list)
for name,folder,pp,rp in specs:
    source=v/folder;p=read(source/'predictions-v1.private.json',pp);r=read(source/'references-v1.private.json',rp)
    if r['prediction_sha256']!=pp:raise ValueError('Freeze mismatch')
    for i,(a,b) in enumerate(zip(p['rows'],r['rows'],strict=True),1):
        if a['ordinal']!=i or b['ordinal']!=i or a['sourceKey']!=b['sourceKey']:raise ValueError('Identity mismatch')
        h=Fraction(b['holistic']['consensus']) if name=='cohesentia' else Fraction(b['human_mean'])
        groups[(name,0)].append((h,Fraction(str(a['direct'])),Fraction(a['cwr']['confidence_projection'])))
s=v/'nextchapter-coherence-20261214';pp='a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da'
p=read(s/'predictions-v1.private.json',pp);r=read(s/'references-released_scalar_coherence_v1.private.json','779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67')
if r['prediction_freeze_sha256']!=pp:raise ValueError('Freeze mismatch')
for i,(a,b) in enumerate(zip(p['cases'],r['cases'],strict=True),1):
    if a['ordinal']!=i or any(a[k]!=b[k] for k in ('ordinal','population','context_ordinal','case_id','story_sha256','condition_sha256')):raise ValueError('Identity mismatch')
    if a['confidence_projection'] is None or a['direct'] is None or a['canonical'] is None:continue
    groups[('nextchapter_'+a['population'],a['context_ordinal'])].append((Fraction(b['target']),Fraction(str(a['direct'])),Fraction(a['confidence_projection'])))
out={}
for label in prior:
    selected=[rows for (name,_),rows in sorted(groups.items()) if name==label]; partitions=Counter();credits=[]
    for rows in selected:
        c=Counter()
        for i,x in enumerate(rows):
            for y in rows[i+1:]:
                if x[0]==y[0]:continue
                h=(x[0]>y[0])-(x[0]<y[0]);d=(x[1]>y[1])-(x[1]<y[1]);f=(x[2]>y[2])-(x[2]<y[2])
                if d==0:partitions['full_tie' if f==0 else 'full_correct' if f==h else 'full_opposite']+=1
                order=d if d else f;c['tie' if not order else 'correct' if order==h else 'opposite']+=1
        n=sum(c.values())
        if n:credits.append(Fraction(2*c['correct']+c['tie'],2*n))
    expected=prior[label]['direct_tied_partition']
    if any(partitions[k]!=expected.get(k,0) for k in ('full_correct','full_opposite','full_tie','full_missing')):raise ValueError('Partition mismatch')
    mean=sum(credits,Fraction())/len(credits)
    if abs(float(mean)-prior[label]['methods']['direct_then_full']['equal_context_credit'])>1e-12:raise ValueError('Credit mismatch')
    out[label]={'direct_tie_partition':dict(partitions),'hybrid_equal_context_credit':float(mean)}
raw=(json.dumps({'policy':'direct_first_hybrid_recount_v1','cohorts':out},sort_keys=True,indent=2)+'\n').encode()
with (root/'recount-v1.json').open('xb') as f:f.write(raw)
print(json.dumps({'sha256':sha(raw),'cohorts':out}))
