"""After the original successful join, replay all first attempts and freeze CWR/direct predictions."""
import argparse,hashlib,json,os,runpy
from pathlib import Path
R=Path(__file__).resolve().parent;V=R.parent;P=R/'prepared-v1';O=R/'live-porter-machery-v1'
PLAN='88f9e297dd73c5f2964e728abd4897695758d77471c726169c4558b6e21f4198'
LAUNCHER='3394d3fbbae59ed658cfb86094ce66324e0801fdbb5576bbfca6aaea703a55d3'
WP_FREEZER='69615d87042d129ab706ef15458e4aa7adf48f32ffefb6432d415cfbe880b8be'
BASE='26dc113297a7a1cf795770cd5f3a9fcd9fd68f173c006bdb5a8260103e8386f9'
TAG='porter-machery-imagery-v1';ARMS=('cwr','direct')
def sha(x):return hashlib.sha256(x).hexdigest()
def read(p,expected=None):
 b=p.read_bytes()
 if expected is not None and sha(b)!=expected:raise ValueError('changed: '+p.name)
 return b
def load(p,expected=None):return json.loads(read(p,expected))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--join-sha256',required=True);ap.add_argument('--session-id',required=True,type=int);a=ap.parse_args()
 plan=load(P/'plan.private.json',PLAN);read(R/'run_study_v1.py',LAUNCHER)
 if plan['reader_values_interpreted'] is not False or len(plan['cases'])!=10:raise ValueError('plan differs')
 plan=dict(plan)
 plan['cases']=[dict(row,ordinal=row['source_poem_id'],story_sha256=row['poem_sha256'],title_sha256=row['context_sha256'],question_ids=plan['question_ids']) for row in plan['cases']]
 join=load(R/'original-join.json',a.join_sha256)
 if (join.get('joined') is not True or join.get('session_id')!=a.session_id or a.session_id<=0 or join.get('exit_code')!=0 or not join.get('tool_chunk_id') or join.get('plan_sha256')!=PLAN or join.get('launcher_sha256')!=LAUNCHER):raise ValueError('original join missing')
 start=load(O/'started.json',join['started_sha256']);terminal=load(O/'terminal.json',join['terminal_sha256'])
 PRIOR=start.get('prior_sha256');FIRST=start.get('first_position')
 if not isinstance(PRIOR,str) or len(PRIOR)!=64 or type(FIRST) is not int or FIRST<=0:raise ValueError('prior binding missing')
 PRIOR_PATH=Path(start['prior_path']).resolve(strict=True)
 if not PRIOR_PATH.is_relative_to(V.resolve(strict=True)):raise ValueError('prior path outside workspace')
 if ((O/'held.json').exists() or start.get('plan_sha256')!=PLAN or start.get('launcher_sha256')!=LAUNCHER or start.get('prior_sha256')!=PRIOR or start.get('prior_path')!=str(PRIOR_PATH) or start.get('first_position')!=FIRST or start.get('instruction_binding_sha256')!=plan['pins']['instructions'] or start.get('automatic_resend') is not False or terminal.get('status')!='completed' or terminal.get('completed_cases')!=10 or terminal.get('completed_arms')!=20 or terminal.get('automatic_resend') is not False or terminal.get('old_positions_released') is not False):raise ValueError('run is not complete')
 prior=load(PRIOR_PATH,PRIOR)
 if prior.get('position')!=FIRST-1 or prior.get('old_positions_released') is not False:raise ValueError('prior position mismatch')
 if {x.name for x in R.glob(f'capacity*-{TAG}.json')}!={f'capacity{i}-{TAG}.json' for i in range(FIRST,FIRST+20)}:raise ValueError('allocation sequence')
 chain=[];previous=PRIOR
 for k in range(20):
  pos=FIRST+k;row=plan['cases'][k//2];arm=ARMS[k%2];path=R/f'capacity{pos}-{TAG}.json';raw=read(path);rec=json.loads(raw)
  schema=row['cwr_schema_sha256'] if arm=='cwr' else plan['direct_schema_sha256']
  expected={'position':pos,'limit':pos,'retained_prior_positions':pos-1,'prior_sha256':previous,'plan_sha256':PLAN,'case':row['ordinal'],'arm':arm,'batch':1,'prompt_sha256':row[f'{arm}_prompt_sha256'],'schema_sha256':schema,'serial':True,'automatic_resend':False,'old_positions_released':False}
  if rec!=expected:raise ValueError('allocation mismatch')
  previous=sha(raw);chain.append({'position':pos,'path':str(path),'sha256':previous})
 if terminal['latest_allocated_position']!=chain[-1]:raise ValueError('last allocation mismatch')
 w=V/'french-poetry-20261215/replay_helper.py';z=V/'french-poetry-20261215/replay_base.py';read(w,WP_FREEZER);read(z,BASE)
 previous_replay=runpy.run_path(str(w));base=runpy.run_path(str(z))
 replay_plan={'runner_sha256':plan['pins']['runner'],'reader_sha256':plan['pins']['reader'],'registry_sha256':plan['pins']['registry'],'bundle_sha256':plan['pins']['bundle'],'bundle_id':'research.poetry_image_language_v1','model':plan['model'],'reasoning':plan['reasoning'],'catalog_sha256':'d376ce60d4b652bc716126ff4e260205474c63b81dc4822bda4dacb2186c8df6','instruction_sha256':plan['pins']['instructions']}
 def study_input(rel):
  p=(P/rel).resolve(strict=True)
  if not p.is_relative_to(P.resolve()):raise ValueError('input escapes')
  return p
 launcher={'RUNTIME':V/'literarytaste-source-20261210/frozen-runtime-v1','BUNDLE':P/'bundle.json','PLAN':P,'study_input':study_input}
 replay=previous_replay['load_replay'](base,launcher,replay_plan);rows=[];seen=set()
 for n,entry in enumerate(plan['cases'],1):
  case=O/f'case-{n:03d}';seal_raw=read(case/'completed.json');seal=base['decode'](seal_raw)
  if seal.get('case')!=n or seal.get('last_position')!=chain[2*n-1]:raise ValueError('completion mismatch')
  row=dict(entry,story_path=f'case-{n:03d}/poem.txt',condition_path=f'case-{n:03d}/title.txt',condition_sha256=entry['title_sha256'],words=entry['word_count'])
  cwr,native=previous_replay['replay_cwr'](case,row,replay_plan,base,launcher,replay,seal['cwr'])
  if not isinstance(native,str) or not native or native in seen:raise ValueError('repeated CWR session')
  seen.add(native);cwd=case/'direct';read(cwd/'codex-model-catalog.json',replay_plan['catalog_sha256']);read(cwd/'schema.json',plan['direct_schema_sha256'])
  if base['decode'](read(cwd/'started.json'))!={'attempt':1,'prompt_sha256':row['direct_prompt_sha256']}:raise ValueError('direct start')
  prompt=read(P/f'case-{n:03d}/direct-prompt.txt',row['direct_prompt_sha256']).decode('utf8')
  raw=read(cwd/'provider.json',seal['direct']['provider_sha256']);provider=base['decode'](raw)
  final=base['verified_artifact'](cwd,provider['provider_artifacts']['codex_message'])
  if sha(final)!=seal['direct']['response_sha256']:raise ValueError('direct final')
  replay[1].verify(cwd,provider,prompt=prompt,model=plan['model'],reasoning=plan['reasoning'],final_raw=final)
  base['verify_instruction'](cwd,provider,replay_plan['instruction_sha256']);answer=base['decode'](final)
  if not isinstance(answer,dict) or set(answer)!={'vividness'} or not (answer['vividness'] is None or type(answer['vividness']) is int and 1<=answer['vividness']<=7):raise ValueError('direct score')
  native=provider['reported']['session_id']
  if not isinstance(native,str) or not native or native in seen:raise ValueError('repeated direct session')
  seen.add(native)
  rows.append({'ordinal':n,'story_sha256':entry['story_sha256'],'title_sha256':entry['title_sha256'],'words':entry['word_count'],'cwr':cwr,'direct':answer['vividness'],'direct_response_sha256':sha(final),'direct_provider_sha256':sha(raw),'completion_sha256':sha(seal_raw)})
 output={'policy':'porter_machery_imagery_predictions_v1','plan_sha256':PLAN,'join_sha256':a.join_sha256,'freezer_sha256':sha(Path(__file__).read_bytes()),'replayed_native_receipts':20,'reference_values_interpreted':False,'original_join_evidence':'controller-saved original tool result, not backend authentication','rows':rows}
 b=(json.dumps(output,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();path=R/'predictions-v1.private.json'
 with path.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 print(json.dumps({'prediction_sha256':sha(b),'cases':len(rows),'native_receipts':20}))
if __name__=='__main__':main()
