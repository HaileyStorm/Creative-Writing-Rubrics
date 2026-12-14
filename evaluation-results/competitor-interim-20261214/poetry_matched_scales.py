"""Count scale endpoints and ties on the matched saved poetry predictions."""
import argparse
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys
GATE='a0c5a7b2084a74d3672468abe48ace249bf8452facd26498c36204bc128f2c61'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('gate',type=Path);p.add_argument('--study-root',type=Path);args=p.parse_args()
 raw=args.gate.read_bytes()
 if sha(raw)!=GATE:raise ValueError('Prediction inventory changed')
 g=json.loads(raw);root=args.study_root or Path(g['study_root'])
 if (g['original_count'],g['remaining_count'],g['excluded_count'],len(g['items']))!=(12,11,1,11):raise ValueError('Cohort changed')
 vals={'cwr':[],'direct':[]}
 for item in g['items']:
  directory=item['directory']
  if Path(directory).name!=directory:raise ValueError('Invalid case directory')
  for relative,key in [('cwr/score.json','cwr'),('aa-request/terminal.json','direct')]:
   name=directory+'/'+relative;b=(root/name).read_bytes();pin=g['files'][name]
   if len(b)!=pin['bytes'] or sha(b)!=pin['sha256']:raise ValueError('Prediction changed')
   d=json.loads(b)
   if key=='cwr':
    if d['status']!='SCORED':raise ValueError('CWR unavailable')
    score=d['final_score']['observed']
   else:
    if d['response']['status']!='SCORED':raise ValueError('Direct unavailable')
    score=d['response']['result']['score']
   vals[key].append(Fraction(str(score)))
 result={}
 for key,(lo,hi) in {'cwr':(Fraction(0),Fraction(100)),'direct':(Fraction(1),Fraction(7))}.items():
  a=vals[key];span=hi-lo
  if len(a)!=11 or any(not lo<=x<=hi for x in a):raise ValueError('Invalid scores')
  result[key]={'exact_floor':sum(x==lo for x in a),'near_floor':sum(x<=lo+span/10 for x in a),'exact_ceiling':sum(x==hi for x in a),'near_ceiling':sum(x>=hi-span/10 for x in a),'ties':sum(x==y for x,y in combinations(a,2))}
 out={'policy':'poetry_matched_scale_usage_v1','planned':12,'completed':11,'pairs':55,'near_endpoint_definition':'outer ten percent of native scale, inclusive','cwr_scale':[0,100],'direct_scale':[1,7],'methods':result,'prediction_inventory_sha256':GATE,'limits':'Selected previously examined development data; different constructs and one held case. Counts do not establish alignment, calibration or independent confirmation. No reference ratings read.'}
 sys.stdout.buffer.write((json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
