"""Descriptive same-configuration breakdown of saved poetry repeat metadata."""
import argparse,ast,hashlib,json,math,statistics
from pathlib import Path
from collections import defaultdict
parser=argparse.ArgumentParser()
parser.add_argument('--report',required=True,type=Path)
parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args()
here=Path(__file__).resolve().parent
script=here/'regenerate.py'
raw=script.read_bytes()
if hashlib.sha256(raw).hexdigest()!='401d85355a47388b5628cfc959d405ddf67fe0e4879846ded07c0611d48e78d8':raise ValueError('projector source mismatch')
tree=ast.parse(raw); nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('require','project_json')]
ns={'json':json};exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned_projector','exec'),ns)
report=args.report
b=report.read_bytes()
if len(b)!=5426453 or hashlib.sha256(b).hexdigest()!='4fea1950e29aad7442d37ae0ce9dbdbfc091069e53131261e7455f2e85cc46d7':raise ValueError('report mismatch')
spec={'per_artifact_hbq_repeatability':[{'native_states':True,'eligible_scalar_delta':True,'contract_and_configuration':True}]}
rows=ns['project_json'](b,spec)['per_artifact_hbq_repeatability'];groups=defaultdict(list)
for row in rows:
 c=row['contract_and_configuration']; same=isinstance(c,dict) and c['actual_configurations_equal'] and not c['original_contract_differences']; group='recorded_same' if same else 'other_or_unavailable';groups[group].append(row)
def summary(rows):
 valid=[r for r in rows if r['native_states']['paired_observed_units']>0]
 vals=[r['native_states']['raw_agreement'] for r in valid];deltas=[r['eligible_scalar_delta'] for r in rows if r['eligible_scalar_delta'] is not None]
 if not all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in vals):raise ValueError('invalid agreement')
 return {'planned':len(rows),'complete_bank_pairs':len(valid),'missing_bank_pairs':len(rows)-len(valid),'mean_bank_raw_agreement':statistics.mean(vals) if vals else None,'min_bank_raw_agreement':min(vals) if vals else None,'max_bank_raw_agreement':max(vals) if vals else None,'eligible_scalar_pairs':len(deltas),'mean_absolute_eligible_scalar_change':statistics.mean(map(abs,deltas)) if deltas else None}
out={k:summary(v) for k,v in groups.items()}
if len(rows)!=36 or sum(x['complete_bank_pairs'] for x in out.values())!=34:raise ValueError('denominator differs')
result={'policy':'poetry_saved_repeat_configuration_descriptive_v1','source_report_sha256':'4fea1950e29aad7442d37ae0ce9dbdbfc091069e53131261e7455f2e85cc46d7','projector_sha256':hashlib.sha256(raw).hexdigest(),'groups':out,'limits':['Same poems repeat across contrasts and are not independent.','Recorded contract/configuration equality does not establish same runtime or provider conditions.','Groups are observational and not randomized; differences cannot be attributed causally to configuration.','Complete banks do not imply eligible scalar scores.'],'provider_calls':0,'new_judgments':0}
data=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode(); p=args.output
with p.open('xb') as f:f.write(data)
print(json.dumps({'sha256':hashlib.sha256(data).hexdigest(),'groups':out}))
