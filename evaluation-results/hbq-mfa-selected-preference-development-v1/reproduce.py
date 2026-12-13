"""Conditional development comparison over selected saved MFA predictions."""
import argparse,ast,hashlib,json
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction

def need(c,m):
 if not c: raise ValueError(m)
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(v): return (json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(p,h):
 b=p.read_bytes();need(sha(b)==h,"pin mismatch");return b
parser=argparse.ArgumentParser()
for flag in ('predictions','frozen-root','source-root','output'):
 parser.add_argument('--'+flag,required=True,type=Path)
args=parser.parse_args(); f=args.frozen_root; source=args.source_root; here=args.output.parent
pred=json.loads(read(args.predictions,'3cd8fd55d974bacad678a41deb9d2e64775f1f611aa0120816e8b086c7766c66'))
selection=json.loads(read(f/'selection.json','395057cc5f9d909d037af8089fe1f300d52c75c8b4912bc00c50c85990e98803'))
extract=read(f/'implementation/extract.py','b0244c81bfa320798142336b8df2a81f834669f8baf31538f4024729c1e42039')
node=next(x for x in ast.parse(extract).body if isinstance(x,ast.ClassDef) and x.name=='SourceProjection')
ns={'json':json,'require':need};exec(compile(ast.Module(body=[node],type_ignores=[]),'pinned_projector','exec'),ns);Project=ns['SourceProjection']
pair_lookup={tuple('mfa-'+h for h in p['excerpt_hashes']):p for p in selection['pairs']}
chosen=[pair_lookup[tuple(ids)] for ids in pred['pairs']];need(len(chosen)==8 and len({x['pair_id'] for x in chosen})==8,'pair identity')
by_id={x['pair_id']:x for x in chosen}; rows={sha(canon(x)):x for x in selection['metadata_rows']}
planned=[x for x in selection['planned_ballots'] if x['pair_id'] in by_id]
need(len({x['ballot_id'] for x in planned})==len(planned),'duplicate ballot')
need({x['ballot_id'] for x in planned}=={b for x in chosen for b in x['planned_ballot_ids']},'ballot completeness')
projects={}
for rec in selection['source_receipts']:
 if not any(x['source_path']==rec['path'] for x in planned): continue
 path=(source/rec['path']).resolve();need(path.is_relative_to(source.resolve()),'source path')
 raw=read(path,rec['sha256']);need(len(raw)==rec['bytes'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==rec['git_blob_sha1'],'blob mismatch');projects[rec['path']]=Project(raw)
counts=defaultdict(Counter); per_pair=defaultdict(Counter); targets=defaultdict(set); planned_pairs=defaultdict(set)
for b in planned:
 need(b['ballot_id']==sha(canon({k:v for k,v in b.items() if k!='ballot_id'})) and b['source_field']=='Preference','ballot identity')
 row=rows[b['metadata_row_sha256']]; pair=by_id[b['pair_id']]
 need(all(row[k]==b[k] for k in ('target_hash','writer_hash','rater_hash','panel','condition','source_path','source_position','target_position','writer_position')) and b['ballot_id'] in pair['planned_ballot_ids'] and sorted(row['excerpt_hashes'])==pair['excerpt_hashes'],'membership')
 p=projects[row['source_path']]; target,start,_=p.entries(p.white(0),object_keys=True)[row['target_position']];writer,start,_=p.entries(start,object_keys=True)[row['writer_position']]
 need(sha(canon(target))==row['target_hash'] and sha(canon(writer))==row['writer_hash'],'source identity')
 start,_=p.entries(start,object_keys=False)[row['source_position']];env=p.entries(start,object_keys=False);need(len(env)==(3 if row['panel']=='expert' else 2),'envelope')
 entries={name:(a,z) for name,a,z in p.entries(env[-1][0],object_keys=True)};rater=env[1] if row['panel']=='expert' else entries['user']
 need(sha(canon(p.value(*rater)))==row['rater_hash'] and sha(canon(p.value(*entries['id'])))==row['judgment_identity_hash'],'rater')
 present='Preference' in entries
 if present: need(p.text[entries['Preference'][0]] not in '[{','preference shape')
 pref=p.value(*entries['Preference']) if present else None
 panel=row['panel']; c=counts[panel]; c['planned']+=1;targets[panel].add(row['target_hash']);planned_pairs[panel].add(b['pair_id'])
 if pref not in ('Excerpt1','Excerpt2'):
  c['missing' if not present else 'unknown']+=1;continue
 winner=row['excerpt_hashes'][0 if pref=='Excerpt1' else 1];need(winner in pair['excerpt_hashes'],'winner')
 scores=[pred['scores']['mfa-'+h][0] for h in pair['excerpt_hashes']]; human=pair['excerpt_hashes'].index(winner); c['binary']+=1
 if scores[0]==scores[1]: c['model_tie']+=1;per_pair[(panel,b['pair_id'])]['ties']+=1
 elif (scores[0]>scores[1])==(human==0): c['correct']+=1;per_pair[(panel,b['pair_id'])]['correct']+=1
 else: c['incorrect']+=1;per_pair[(panel,b['pair_id'])]['incorrect']+=1
for panel,c in counts.items():
 c['planned_targets']=len(targets[panel]);c['planned_pairs']=len(planned_pairs[panel]);c['pairs_with_binary_ballots']=len({p for q,p in per_pair if q==panel})
 c['determinate']=c['correct']+c['incorrect']; c['accuracy']=c['correct']/c['determinate'] if c['determinate'] else None
 pair_rates=[Fraction(v['correct'],v['correct']+v['incorrect']) for (q,p),v in per_pair.items() if q==panel and v['correct']+v['incorrect']]
 c['equal_pair_accuracy']=float(sum(pair_rates,Fraction())/len(pair_rates)) if pair_rates else None
vals={k:dict(v) for k,v in counts.items()}
report={'policy':'mfa_saved_sol_selected_preference_development_v1','prediction_sha256':'3cd8fd55d974bacad678a41deb9d2e64775f1f611aa0120816e8b086c7766c66','selection_sha256':'395057cc5f9d909d037af8089fe1f300d52c75c8b4912bc00c50c85990e98803','panels':vals,'selected_pairs':8,'provider_calls':0,'candidate_promoted':False,'limitations':['Availability-selected; reference exposure unknown; not confirmation.','Pairs share artifacts and may share raters and targets.','Recomputed predictions match prior aggregate; original individual score bytes not authenticated.','Baseline and ladder predictions identical; no matched scalar comparator.']}
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();out=args.output
with out.open('xb') as w: w.write(raw)
print(json.dumps({'sha256':sha(raw),'panels':vals}))
