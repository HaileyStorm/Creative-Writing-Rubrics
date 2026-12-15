"""Independently recount matched credits and ties from the frozen imagery outputs."""
import argparse
import sys
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--private-root',type=Path,required=True)
ROOT=parser.parse_args().private_root.resolve()
PINS={
  'predictions-combined-v1.private.json':'4166e29ade216899e7576541422f12d4de1826c1916a1af588989c57da09c4f5',
  'references-combined-v1.private.json':'c2551e3f5ad6b1de119f85aa91d4198dbd184ddda5499e7b5cc5decc66f93ff9',
  'prepared-v1/manifest.private.json':'eb9f5856324f6b896c062c6040b3a9176dc0df2ef54e63a46efac15b549b8d69',
  'aggregate-combined-v1.json':'7ab9bf6ac85113bf75982b46e4bf834c4a475912b5844127d13be98086bca400',
}
def digest(b): return hashlib.sha256(b).hexdigest()
def load(name):
    b=(ROOT/name).read_bytes()
    if digest(b)!=PINS[name]: raise ValueError('Changed input: '+name)
    return json.loads(b)
pred=load('predictions-combined-v1.private.json')
ref=load('references-combined-v1.private.json')
prep=load('prepared-v1/manifest.private.json')
claimed=load('aggregate-combined-v1.json')
by={(x['kind'],x.get('case',x.get('pair')),x.get('orientation')):x for x in pred['results']}
refs={x['case']:x for x in ref['aggregates']}
if len(by)!=len(pred['results']) or len(refs)!=len(ref['aggregates']): raise ValueError('Duplicate identity')
totals=Counter();credits=Counter();endpoints=Counter()
for pair in prep['pairs']:
    name=pair['pair']; a,b=pair['first_case'],pair['second_case']
    if name not in ref['matched_pairs']: continue
    ra,rb=refs[a]['mean_exact'],refs[b]['mean_exact']
    if ra is None or rb is None: totals['missing_reference']+=1;continue
    delta=Fraction(ra)-Fraction(rb)
    if not delta: totals['reference_ties']+=1;continue
    totals['strict']+=1
    for kind,field in [('cwr','score'),('direct','rating')]:
        x=Fraction(str(by[(kind,a,None)][field]));y=Fraction(str(by[(kind,b,None)][field]))
        direction=(x>y)-(x<y);reference=(delta>0)-(delta<0)
        credits[kind]+=Fraction(1,2) if not direction else int(direction==reference)
        totals[kind+'_ties']+=int(not direction)
        if kind=='cwr':endpoints['cwr_ceiling']+=int(x==100)+int(y==100)
        else:endpoints['direct_ceiling']+=int(x==7)+int(y==7)
    directions=[]
    for orientation in ('ab','ba'):
        preference=by[('pair',name,orientation)]['preference']
        direction={'A':1,'B':-1,'TIE':0}[preference]
        if orientation=='ba': direction=-direction
        directions.append(direction)
        credits['pairwise']+=Fraction(1,2)*(Fraction(1,2) if not direction else int(direction==((delta>0)-(delta<0))))
    totals['orientation_reversals']+=int(directions[0]*directions[1]==-1)
    totals['orientation_same_strict']+=int(directions[0]==directions[1] and directions[0]!=0)
if (totals['strict']!=claimed['strict_matched_pairs'] or totals['reference_ties']!=claimed['reference_ties']
    or totals['cwr_ties']!=claimed['model_ties']['cwr'] or totals['direct_ties']!=claimed['model_ties']['direct']
    or totals['orientation_reversals']!=claimed['pairwise_orientation']['strict_reversal']
    or totals['orientation_same_strict']!=claimed['pairwise_orientation']['same_strict']
    or endpoints['cwr_ceiling']!=claimed['matched_score_endpoints']['cwr']['exact_ceiling']
    or endpoints['direct_ceiling']!=claimed['matched_score_endpoints']['direct']['exact_ceiling']):
    raise ValueError('Count mismatch')
for k,v in [('cwr','cwr'),('direct','direct'),('pairwise','candidate')]:
    if credits[k]/totals['strict']!=Fraction(claimed['mean_credit'][v]['exact']):raise ValueError('Credit mismatch')
result={'inputs':PINS,'prediction_matched_pairs':len(ref['matched_pairs']), 'counts':dict(totals),
        'credits':{k:str(v) for k,v in sorted(credits.items())},'exact_ceiling_counts':dict(endpoints),
        'scope':'Independent rational recount of saved matched records; does not independently verify bootstrap or native provider.'}
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
sys.stdout.buffer.write(raw)
