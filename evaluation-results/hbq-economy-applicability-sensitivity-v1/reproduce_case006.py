"""Re-score one saved bank with explicitly hypothetical applicability states."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json, os, sys

sys.dont_write_bytecode=True
HERE=Path(sys.argv[1])
REPO=Path(sys.argv[2])
QUESTION='core.economy_and_relevance.no_flattening'
def digest(raw):return sha256(raw).hexdigest()
def load(path,pin=None):
    raw=path.read_bytes()
    if pin is not None and digest(raw)!=pin:raise ValueError('Changed source: '+path.name)
    return raw
manifest=json.loads(load(HERE/'verified-predictions/manifest-known-through-061.json',
                         '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))
rows=[r for r in manifest['records'] if r['case']==6]
assert len(rows)==1
rec_raw=load(HERE/'verified-predictions/case-006.json',rows[0]['sha256'])
assert len(rec_raw)==rows[0]['bytes']
proof=json.loads(rec_raw)['cwr_local_replay'];root=HERE/'case-006/cwr-run'
saved_raw=load(root/'score.json',proof['score_sha256']);saved=json.loads(saved_raw)
verdict_raw=load(root/'verdicts.jsonl');verdicts=[json.loads(x) for x in verdict_raw.splitlines() if x.strip()]
assert len(verdicts)==178 and len({x['question_id'] for x in verdicts})==178
previous=None;batched=[]
for n in range(1,proof['batch_count']+1):
    raw=load(root/f'responses/batch-{n:04d}.json');batch=json.loads(raw)
    assert batch['batch']==n and batch['previous_checkpoint_sha256']==previous
    previous=digest(raw);batched.extend(batch['normalized_verdicts'])
assert previous==proof['checkpoint_sha256'] and batched==verdicts
original=[v for v in verdicts if v['question_id']==QUESTION]
assert len(original)==1 and original[0]['verdict']=='NOT_APPLICABLE'
os.environ['HBQRS_ROOT']=str(REPO);sys.path.insert(0,str(REPO/'src'))
from hbqrs import core, paths, weights
modules=core.load_modules(paths.registry_path());bundle=core.resolve_bundle(core.load_bundles(paths.bundles_path()),'prose.short_story')
modules,bundle,_=weights.materialize_weight_profile(modules,bundle,None)
baseline=core.score_bundle(modules,bundle,verdicts,artifact_id='story')
assert baseline['final_score']==saved['final_score'] and baseline['coverage']==saved['coverage'] and baseline['status']==saved['status']
def view(score):return {k:score[k] for k in ('status','final_score','coverage','active_nominal_points','inactive_points_reallocated')}
alternatives={}
for state in ('YES','CANNOT_ASSESS'):
    changed=deepcopy(verdicts);next(v for v in changed if v['question_id']==QUESTION)['verdict']=state
    alternatives[state]=view(core.score_bundle(modules,bundle,changed,artifact_id='story'))
result={'policy':'single_leaf_applicability_sensitivity_v1','case':6,'question_id':QUESTION,
        'original_state':'NOT_APPLICABLE','baseline':view(baseline),'hypothetical':alternatives,
        'saved_score_sha256':digest(saved_raw),'saved_verdicts_sha256':digest(verdict_raw),
        'checkpoint_sha256':previous,'scorer_sha256':digest(load(REPO/'src/hbqrs/core.py')),
        'registry_sha256':digest(load(paths.registry_path())),'bundle_sha256':digest(load(paths.bundles_path())),
        'limitations':'Hypothetical direct-score replay of one outcome-selected case, with original evidence and all other verdicts retained. It is not a new judgment, proof of an error, native authentication, human alignment or a proposed automatic recoding.'}
raw=(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
sys.stdout.buffer.write(raw)
