"""Compare panel majority directions on the existing eight selected pairs."""
import argparse,hashlib,json,sys
from pathlib import Path
from collections import Counter
parser=argparse.ArgumentParser()
for flag in ('predictions','frozen-root','source-root','aggregate','output'):
 parser.add_argument('--'+flag,required=True,type=Path)
args=parser.parse_args(); here=Path(__file__).resolve().parent
source=(here/'reproduce.py').read_bytes()
if hashlib.sha256(source).hexdigest()!='9e390ac090db89b269962ff04ecd641047392dcc053836c1760d107aa2e40d76': raise ValueError('analysis source mismatch')
base=args.aggregate.read_bytes()
if hashlib.sha256(base).hexdigest()!='bfdb59f93c4919eb382fc12a2faed97d5fe186e53d2ddb0153d8d493762b4675': raise ValueError('aggregate mismatch')
head,sep,tail=source.decode().partition('for panel,c in counts.items():')
if not sep: raise ValueError('analysis boundary missing')
sys.argv=['reproduce.py','--predictions',str(args.predictions),'--frozen-root',str(args.frozen_root),'--source-root',str(args.source_root),'--output',str(args.output)]
ns={'__file__':str(here/'reproduce.py')};exec(compile(head,'pinned_selected_analysis','exec'),ns)
reference=json.loads(base)
for panel,c in ns['counts'].items():
 for field in ('planned','binary','correct','incorrect'):
  if c[field]!=reference['panels'][panel][field]: raise ValueError('original aggregate mismatch')
results=Counter()
for pair in ns['chosen']:
 votes=[ns['per_pair'].get((panel,pair['pair_id']),Counter()) for panel in ('expert','lay')]
 if any(v['ties'] or v['correct']+v['incorrect']==0 for v in votes):
  results['unavailable_or_model_tie']+=1;continue
 dirs=[(v['correct']>v['incorrect'])-(v['correct']<v['incorrect']) for v in votes]
 if 0 in dirs:
  results['at_least_one_panel_tied']+=1
 elif dirs[0]==dirs[1]:
  results['panel_majorities_agree']+=1
  results['both_favor_cwr_choice' if dirs[0]==1 else 'both_oppose_cwr_choice']+=1
 else: results['panel_majorities_disagree']+=1
if sum(results[k] for k in ('unavailable_or_model_tie','at_least_one_panel_tied','panel_majorities_agree','panel_majorities_disagree'))!=8: raise ValueError('pair denominator')
report={'policy':'mfa_selected_panel_majority_development_v1','pairs':8,'counts':dict(results),'prediction_sha256':'3cd8fd55d974bacad678a41deb9d2e64775f1f611aa0120816e8b086c7766c66','source_aggregate_sha256':hashlib.sha256(base).hexdigest(),'limitations':['Availability-selected pairs; shared targets, artifacts and potentially raters.','Majorities are descriptive; no inference about population or human reliability.','Comparison uses only panels and saved CWR scores; no independent model comparator.'],'provider_calls':0}
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();out=args.output
with out.open('xb') as f:f.write(raw)
print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'counts':dict(results)}))
