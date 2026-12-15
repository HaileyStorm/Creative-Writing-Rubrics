"""Post-hoc shared-assessed-criteria WPB sensitivity; never changes canonical results."""
import hashlib,json,runpy,collections,sys
from pathlib import Path
from fractions import Fraction
H=Path(sys.argv[1]).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p, expected):
 b=p.read_bytes()
 if sha(b)!=expected:raise ValueError("Changed source: "+p.name)
 return b

def shared_group(a,b,key,point):
 left={g[key]:g for g in a};right={g[key]:g for g in b}
 if len(left)!=len(a) or len(right)!=len(b) or left.keys()!=right.keys():raise ValueError('Group identity mismatch')
 out=[]
 for name,ga in left.items():
  gb=right[name]
  if ga[point]!=gb[point]:raise ValueError('Group value mismatch')
  qa={q['question_id']:q for q in ga['questions']};qb={q['question_id']:q for q in gb['questions']}
  if len(qa)!=len(ga['questions']) or len(qb)!=len(gb['questions']) or qa.keys()!=qb.keys():raise ValueError('Question identity mismatch')
  if any(qa[k]['weight']!=qb[k]['weight'] for k in qa):raise ValueError('Weight mismatch')
  for q in list(qa.values())+list(qb.values()):
   if q['verdict'] not in ('YES','NO','NOT_APPLICABLE','CANNOT_ASSESS'):raise ValueError('Unknown verdict')
  common=[k for k in qa if qa[k]['verdict'] in ('YES','NO') and qb[k]['verdict'] in ('YES','NO')]
  out.append((Fraction(str(ga[point])),qa,qb,common))
 return out

def evaluate(a,b):
 if any(x['status']!='SCORED' or x['hard_gate_status']!='VALID' for x in (a,b)):raise ValueError('Invalid status')
 domain=shared_group(a['domains'],b['domains'],'domain_id','nominal_points')
 penalty=shared_group(a['penalties'],b['penalties'],'module_id','cap_points')
 def calc(side):
  active=sum((points for points,qa,qb,ids in domain if ids),Fraction())
  if not active:raise ValueError('No common assessed domains')
  base=Fraction()
  for points,qa,qb,ids in domain:
   if ids:
    q=(qa,qb)[side];den=sum((Fraction(str(q[k]['weight'])) for k in ids),Fraction());num=sum((Fraction(str(q[k]['weight'])) for k in ids if q[k]['verdict']=='YES'),Fraction())
    base+=points*num/den
  base=100*base/active
  deduction=Fraction()
  for cap,qa,qb,ids in penalty:
   if ids:
    q=(qa,qb)[side];den=sum((Fraction(str(q[k]['weight'])) for k in ids),Fraction());bad=sum((Fraction(str(q[k]['weight'])) for k in ids if q[k]['verdict']=='NO'),Fraction())
    deduction+=cap*bad/den
  return max(Fraction(),base-deduction)
 return (calc(0),calc(1)), {'domain_questions':sum(len(qa) for _,qa,_,_ in domain),'domain_shared_assessed':sum(len(ids) for *_,ids in domain),'penalty_questions':sum(len(qa) for _,qa,_,_ in penalty),'penalty_shared_assessed':sum(len(ids) for *_,ids in penalty),'inactive_common_domains':sum(not ids for *_,ids in domain),'inactive_common_penalty_groups':sum(not ids for *_,ids in penalty)}

def main():
 basepath=H/'analyze_seven_preferences_v1.py'
 if sha(basepath.read_bytes())!='79401e3b4b461723965cd63d126b229c5aa44dcbda1000ddcbb3029ed02a5fd0':raise ValueError('Analyzer changed')
 base=runpy.run_path(str(basepath))
 freeze=base['decode'](read(H/'predictions-freeze-v1.json','352bf70a37d25b8b71d77c2dde25ca9e6114e2f813eafbf7baec8cbc5374e2c3'));base['validate_freeze'](freeze)
 target=read(Path(sys.argv[2]),base['TARGET_SHA']);selected=base['select_rows'](target,base['IDS'])
 counts=collections.Counter();support=[];equal_check=0
 for case in freeze['cases']:
  reports=[]
  for side in ('a','b'):
   r=H/'live-pairs-v2'/case['cell_id']/('cwr-'+side)/'score.json'
   reports.append(base['decode'](read(r,case['score_and_verdict_hashes'][side]['score_sha256'])))
  scores,coverage=evaluate(*reports);support.append(coverage)
  pref=selected[case['cell_id']]
  if pref['source_row_sha256']!=case['source_row_sha256']:raise ValueError('Target source mismatch')
  pred='A' if scores[0]>scores[1] else 'B' if scores[1]>scores[0] else 'TIE'
  counts['shared_'+('ties' if pred=='TIE' else 'wins' if pred==pref['preferred_side'] else 'losses')]+=1
  prior=case['baseline_direction']; counts['point_'+('ties' if prior=='TIE' else 'wins' if prior==pref['preferred_side'] else 'losses' if prior in ('A','B') else 'unavailable')]+=1
  counts['directions_changed' if pred!=prior else 'directions_same']+=1
  if coverage['domain_shared_assessed']==coverage['domain_questions'] and coverage['penalty_shared_assessed']==coverage['penalty_questions']:
   for j in (0,1):
    if abs(float(scores[j])-reports[j]['final_score']['observed'])>0.00011:raise ValueError('Fully shared case did not reproduce rounded score')
   equal_check+=1
 result={'policy':'wpb_shared_assessed_criteria_exploratory_v1','completed_pairs':len(support),'counts':dict(sorted(counts.items())),'common_support_minmax':{k:[min(x[k] for x in support),max(x[k] for x in support)] for k in support[0]},'fully_assessed_pairs_score_reproduction':equal_check,'limits':['Post-hoc seven selected pairs with known references, not confirmation.','Drops any criterion not assessed YES/NO for both artifacts; meaningful differing applicability and penalties may be excluded.','Support differs by pair: projected numbers are conditional comparisons, not original CWR scores or comparable across pairs.','Report-visible weights and groups do not authenticate full context or original model calls.']}
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 sys.stdout.buffer.write(raw)
if __name__=='__main__':main()
