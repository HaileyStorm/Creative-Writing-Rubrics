"""Check the published aggregate arithmetic without private source data."""
from fractions import Fraction
import json
from pathlib import Path

d=json.loads((Path(__file__).parent/'direct-ties.json').read_bytes())
blocks=d['subgroups'];assert d['common_pairs']==63
credits={}
for name,block in blocks.items():
    n=block['pairs'];scores={}
    for method,counts in block['outcomes'].items():
        assert sum(counts[x] for x in ('matches','ties','opposes'))==n
        scores[method]=Fraction(2*counts['matches']+counts['ties'],2*n)
    assert scores['cwr']-scores['direct']==Fraction(block['cwr_minus_direct'])
    credits[name]=(n,scores['cwr']-scores['direct'])
assert credits['direct_tie']==(24,Fraction(1,6))
assert credits['direct_directional']==(39,Fraction(2,39))
assert sum(n*delta for n,delta in credits.values())==6
print('Difference in tie subset: 1/6; directional subset: 2/39; total: 6/63.')
