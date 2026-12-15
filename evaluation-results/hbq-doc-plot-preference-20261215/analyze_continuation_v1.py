"""Analyze frozen DOC predictions and selected references; emit aggregate data only."""
import argparse,collections,hashlib,json,math,os,random
from pathlib import Path
R=Path(__file__).resolve().parent
PLAN='ab5f7cc1346cd62f5ff0a06a57ec0e20df0eb5b327f6015359d61d589d111e07'
AMEND='92c1ea767a1e23edf83c6295598c3e3fe7540d509d67491583c1a339f5a92db1'
VOCAB='11c9cf96f27c03bb77a1c17d4408100665daac9dcd9a964e33cf43aa84597707'
Q1={'Plot A':1,'Plot B':-1,'Both are interesting; hard to say which is better':0,'Neither is interesting; hard to say which is better':0}
Q5={'Plot A':1,'Plot B':-1,'I liked elements in both equally':0,'I did not identify with or care for either':0}
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(path,pin):
 raw=path.read_bytes()
 if sha(raw)!=pin:raise ValueError('Changed input: '+str(path))
 return json.loads(raw)
def choice(x,reverse=False):
 if x=='first_plot':return -1 if reverse else 1
 if x=='second_plot':return 1 if reverse else -1
 if x in ('both_good','both_bad'):return 0
 return None
def combined(f,r):
 if f is None or r is None:return None
 if f==r:return f
 return 'discordant'
def direction(a,b):
 if a is None or b is None:return None
 return (a>b)-(a<b)
def eligible_score(score):
 if score['status']!='SCORED' or score['hard_gate_status']!='VALID':return None
 value=score['final_score']['observed']
 if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=100:raise ValueError('Invalid CWR score')
 return value
def character(score):
 if eligible_score(score) is None:return None
 found=[d for d in score['domains'] if d['domain_id']=='character']
 if len(found)!=1:return None
 d=found[0]
 if not d['active'] or d['nominal_points']<=0:return None
 v=d['score']['observed']/d['nominal_points']
 if not math.isfinite(v) or not 0<=v<=1:raise ValueError('Invalid character score')
 return v
def credit(pred,ref):
 if pred is None or pred=='discordant':return None
 return .5 if pred==0 else float(pred==ref)
def summarize(rows,method,reference,indices):
 d=collections.Counter()
 for i in indices:
  ref=reference[i];p=rows[i][method]
  if ref is None:d['reference_missing']+=1
  elif ref==0:d['reference_tie']+=1
  elif p is None:d['prediction_missing']+=1
  elif p=='discordant':d['discordant']+=1
  elif p==0:d['prediction_tie']+=1
  elif p==ref:d['agree']+=1
  else:d['opposite']+=1
 n=d['agree']+d['prediction_tie']+d['opposite']
 return {'agree':d['agree'],'prediction_tie':d['prediction_tie'],'opposite':d['opposite'],'discordant':d['discordant'],'prediction_missing':d['prediction_missing'],'reference_tie':d['reference_tie'],'reference_missing':d['reference_missing'],'strict_scored':n,'pair_credit':(d['agree']+.5*d['prediction_tie'])/n if n else None}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--predictions-sha256',required=True);ap.add_argument('--references-sha256',required=True);a=ap.parse_args()
 plan=load(R/'prepared-v1/plan.private.json',PLAN);pred=load(R/'predictions-continuation-v1.private.json',a.predictions_sha256);refs=load(R/'references-continuation-v1.private.json',a.references_sha256)
 if sha((R/'POSITION-CONTROLS-v1.md').read_bytes())!=AMEND:raise ValueError('Amendment changed')
 vocabulary=load(R/'unselected-vocabulary-v1.json',VOCAB)
 if set(vocabulary['vocabulary']['q1'])!=set(Q1) or set(vocabulary['vocabulary']['q5'])!=set(Q5):raise ValueError('Observed vocabulary differs')
 if pred['policy']!='doc_plot_predictions_v1' or pred['plan_sha256']!=PLAN or pred['native_receipts_replayed']!=270 or pred.get('missing_pair')!=3 or pred['human_response_values_decoded'] is not False or refs['policy']!='doc_plot_selected_references_v1' or refs['plan_sha256']!=PLAN or refs['prediction_sha256']!=a.predictions_sha256:raise ValueError('Freeze provenance differs')
 if len(pred['cases'])!=15 or len(refs['cases'])!=15 or len(plan['pairs'])!=16:raise ValueError('Scope differs')
 rows=[];q1=[];q5=[];human=collections.Counter();direct=collections.Counter();status=collections.Counter();scores=[]
 for target,pc,rc in zip((p for p in plan['pairs'] if p['ordinal']!=3),pred['cases'],refs['cases'],strict=True):
  if (target['ordinal'],target['source_id'])!=(pc['ordinal'],pc['source_id']) or (target['ordinal'],target['source_id'])!=(rc['ordinal'],rc['source_id']):raise ValueError('Selection differs')
  p1,p2=pc['plots']
  if (p1['side'],p2['side'])!=('a','b'):raise ValueError('Plot order differs')
  a_score,b_score=eligible_score(p1['score']),eligible_score(p2['score'])
  for plot,v in ((p1,a_score),(p2,b_score)):
   status[plot['score']['status']]+=1
   if v is not None:scores.append(v)
  f,r=pc['direct']
  if (f['order'],r['order'])!=('forward','reverse'):raise ValueError('Presentation order differs')
  direct['forward_'+f['choice']]+=1;direct['reverse_'+r['choice']]+=1
  fval=choice(f['choice']);rval=choice(r['choice'],True)
  q1.append(Q1.get(rc['q1']));q5.append(Q5.get(rc['q5']))
  human['q1_'+('plot_a' if Q1.get(rc['q1'])==1 else 'plot_b' if Q1.get(rc['q1'])==-1 else 'both_good' if rc['q1']=='Both are interesting; hard to say which is better' else 'both_bad' if rc['q1']=='Neither is interesting; hard to say which is better' else 'missing')]+=1
  human['q5_'+('plot_a' if Q5.get(rc['q5'])==1 else 'plot_b' if Q5.get(rc['q5'])==-1 else 'both_good' if rc['q5']=='I liked elements in both equally' else 'both_bad' if rc['q5']=='I did not identify with or care for either' else 'missing')]+=1
  rows.append({'cwr':direction(a_score,b_score),'length':direction(p1['words'],p2['words']),'direct_forward':fval,'direct_reverse':rval,'direct_both':combined(fval,rval),'always_a':1,'always_b':-1,'character':direction(character(p1['score']),character(p2['score']))})
 methods=('cwr','direct_both','direct_forward','direct_reverse','length','always_a','always_b')
 allidx=list(range(len(rows)));common=[i for i in allidx if q1[i] in (-1,1) and all(rows[i][m] is not None and rows[i][m]!='discordant' for m in ('cwr','direct_both','length'))]
 by_method={m:summarize(rows,m,q1,allidx) for m in methods}
 matched={m:summarize(rows,m,q1,common) for m in methods}
 differences=None
 if common:
  vals=[credit(rows[i]['cwr'],q1[i])-credit(rows[i]['direct_both'],q1[i]) for i in common]
  rng=random.Random(20261215);boot=sorted(sum(rng.choice(vals) for _ in vals)/len(vals) for _ in range(5000))
  differences={'cwr_minus_direct_both':sum(vals)/len(vals),'conditional_pair_bootstrap_95':[boot[124],boot[4874]],'pairs':len(vals)}
 direct['both_order_strict_agreement']=sum(rows[i]['direct_both'] in (-1,1) for i in allidx)
 direct['both_order_tie']=sum(rows[i]['direct_both']==0 for i in allidx)
 direct['order_discordant']=sum(rows[i]['direct_both']=='discordant' for i in allidx)
 direct['missing']=sum(rows[i]['direct_both'] is None for i in allidx)
 out={'policy':'doc_plot_analysis_v1','plan_sha256':PLAN,'amendment_sha256':AMEND,'vocabulary_sha256':VOCAB,'prediction_sha256':a.predictions_sha256,'reference_sha256':a.references_sha256,'planned_pairs':16,'completed_pairs':15,'missing_pair':3,'planned_outlines':32,'human_reference_counts':dict(sorted(human.items())),'cwr_status_counts':dict(sorted(status.items())),'cwr_scale':{'eligible':len(scores),'floor_exact':sum(v==0 for v in scores),'near_floor_le_10':sum(v<=10 for v in scores),'ceiling_exact':sum(v==100 for v in scores),'near_ceiling_ge_90':sum(v>=90 for v in scores),'distinct':len(set(scores))},'direct_choices_and_order':dict(sorted(direct.items())),'primary_per_method':by_method,'primary_common_subset':matched,'common_strict_pairs':len(common),'cwr_minus_direct_common':differences,'secondary_q5_character':summarize(rows,'character',q5,allidx),'secondary_q5_length':summarize(rows,'length',q5,allidx),'limitations':['Single reviewer per pair; readers may repeat and samples share generation process.','Fifteen of sixteen planned pairs completed; pair 3 was interrupted and is missing. These pairs are exploratory and not independent confirmation.','CWR overall, direct plot interest and source human judgments are different measurement conditions.','Character domain versus Q5 is a construct-mismatched secondary comparison.','Bootstrap resamples pairs, not reviewers; it is conditional and may understate dependence.','Source aggregate order imbalance was known before the added position controls.']}
 raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with (R/'analysis-continuation-v1.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 print(json.dumps({'sha256':sha(raw),'common_strict_pairs':len(common),'planned_pairs':16}))
if __name__=='__main__':main()
