"""Saved-output verifier V2: explicit V6 original-to-copy provenance bridge."""
from __future__ import annotations
import argparse,hashlib,json,math,os
from collections import Counter
from pathlib import Path,PurePosixPath

IDS={'architecture','disjoint','figurative','fullbook','native_f','poetryr3','qpc24','revision','scope_five_root_metadata'}
SOURCE_PINS={'v3':'6896bea8cafa57ac9131ef54ebeb89a84c3ebc6d70227989c063012abfb16ad2','v7':'c858d5081c33b22a79c45bb2963427e661392860dec8ca34df42dbab771b254b','v8':'1ba96283fcba0719a49e5b91b3f801ffcf42b7e34fa46591e960b9e0e44ad141','v9':'328eaee6eb440b9371504389ff748f6ed9076c71b82d134558b910c0e980ff91','v14':'b07a1899ac2b75e9eb3a229a0c151f546f13e8a5ff7541c77c7c577ca8684975','v13':'7d1fabc5dbceb7ab2d1e82e5577e822eff3a809b8e1c947a8c327d009c7cff1f','pilot':'f6b950aac977d1e875e733623c7358a794d4287030123967e20b3b3604e76c8b'}
POLICIES={'v3':'historical_cohort_count_regeneration_v3',**{f'v{n}':f'historical_disposition_coverage_registry_v{n}' for n in (7,8,9)},'v14':'historical_v14_train_receipt_metadata_v1','v13':'historical_v13_train_receipt_metadata_v1','pilot':'historical_v14_pilot_receipt_preparation_metadata_v1'}
TRANSITIONS={7:('hbq-human-alignment-optimizer-v14-dspy-train-expansion-result-v1','v14_train_receipt_metadata','qualified_v14_train_metadata_binding'),8:('hbq-human-alignment-optimizer-v13-train-expansion-result-v1','v13_train_receipt_metadata','qualified_v13_train_metadata_binding'),9:('hbq-human-alignment-optimizer-v14-dspy-train-pilot-result-v1','v14_pilot_receipt_preparation_metadata','qualified_v14_pilot_metadata_binding')}
V6_ORIGINALS={'recipe':{'root':'repository','locator':'evaluation-results/hbq-census-pass-b-dispositions-v1/registry-v6.recipe.json','sha256':'d646f7d0c97ad4c0f82d89f0894e796d58b662140f51d3d741f2deab256f08bd','bytes':3311},'implementation':{'root':'repository','locator':'evaluation-results/hbq-census-pass-b-dispositions-v1/registry_v6.py','sha256':'a060e596c531c5dc9924ac5a53ec168d2bbbc8bb0494d57173a8d06c47b230a9','bytes':14247}}
LIMIT=64*1024*1024
def require(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def same(a,b):return enc(a)==enc(b)
def parse(raw):
 def pairs(items):
  out={}
  for k,v in items:
   require(k not in out,'Duplicate JSON key');out[k]=v
  return out
 def finite(text):
  v=float(text);require(math.isfinite(v),'Nonfinite JSON');return v
 try:return json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_float=finite,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Nonfinite JSON')))
 except (UnicodeDecodeError,json.JSONDecodeError,RecursionError) as exc:raise ValueError('Malformed metadata JSON') from exc
def integer(value):return type(value) is int and value>=0
def zero(value):return type(value) is int and value==0

class Inputs:
 def __init__(self,roots):self.roots={k:Path(v).resolve() for k,v in roots.items()};self.seen={}
 def read(self,pin,*,json_value=False):
  require(isinstance(pin,dict) and set(pin)=={'root','locator','sha256','bytes'},'Exact root/locator/hash/size pin required')
  require(pin['root'] in self.roots and isinstance(pin['locator'],str) and integer(pin['bytes']) and pin['bytes']<=LIMIT,'Unknown root or oversized input')
  root=self.roots[pin['root']];rel=Path(pin['locator']);require(not rel.is_absolute() and '..' not in rel.parts,'Relative source locator required')
  path=(root/rel).resolve();require(path.is_relative_to(root),'Input escapes configured root')
  if path in self.seen:require(all(self.seen[path][k]==pin[k] for k in ('sha256','bytes')),'Conflicting commitments for one resolved input')
  with path.open('rb') as f:raw=f.read(LIMIT+1)
  require(len(raw)==pin['bytes'] and sha(raw)==pin['sha256'],'Pinned saved bytes differ')
  self.seen[path]=dict(pin)
  return parse(raw) if json_value else raw
 def stable(self):
  for path,pin in list(self.seen.items()):self.read(pin)

def bundle(name,spec,inputs):
 roles={'report','terminal','recipe','implementation'}|({'private_ledger'} if name!='v3' else set())
 require(set(spec)==roles,'Unexpected bundle role')
 raw={role:inputs.read(pin) for role,pin in spec.items()}
 require(sha(raw['implementation'])==SOURCE_PINS[name],'Unqualified supplied implementation bytes')
 report,terminal,recipe=(parse(raw[k]) for k in ('report','terminal','recipe'))
 require(report['policy']==terminal['policy']==recipe['policy']==POLICIES[name],'Policy mismatch')
 require(terminal['state']=='completed' and terminal.get('dry_run',False) is False,'Saved run is not completed')
 require(terminal['report_sha256']==sha(raw['report']),'Terminal/report binding differs')
 recipe_key='recipe_file_sha256' if name in ('v7','v8','v9') else 'recipe_sha256'
 for field,role in ((recipe_key,'recipe'),('implementation_sha256','implementation')):
  require(report[field]==terminal[field]==sha(raw[role]),'Recipe/source byte binding differs')
 if name!='v3':require(report['private_ledger_sha256']==terminal['private_ledger_sha256']==sha(raw['private_ledger']),'Opaque private-ledger hash differs')
 else:require(terminal['output_written'] is True,'v3 output was not written')
 if name in ('v7','v8','v9'):
  require(terminal['dry_run'] is False,'Registry dry-run is not a completion')
  require(same(report['inventory'],terminal['inventory']),'Registry terminal inventory differs')
  for obj in (report,terminal):require(zero(obj['provider_calls_made']) and zero(obj['new_provider_votes']),'Registry adds provider votes')
 else:
  require(terminal['output_written'] is True,'Metadata output was not written')
  for obj in (report,terminal):require(zero(obj['provider_calls']) and zero(obj['new_votes']),'Saved export adds provider votes')
 return {'report':report,'terminal':terminal,'recipe':recipe,'pins':spec}

def pin_matches(source,local):
 require(isinstance(source,dict) and integer(source.get('bytes')) and source.get('sha256')==local['sha256'] and source.get('bytes')==local['bytes'],'Original-reference/copied-byte commitment differs')

def bridge_v6(previous,source):
 """Preserve exact report/receipt identities and the two documented saved copies."""
 links=[]
 for role,source_role in (('report','registry_report'),('recipe','registry_recipe'),('implementation','registry_implementation'),('receipt','registry_terminal')):
  original,saved=source[source_role],previous[role]
  if role in ('report','receipt'):
   require(same(saved,original),'v3/v6 report or receipt provenance differs');kind='same declared source pin'
  else:
   require(same(original,V6_ORIGINALS[role]),'Exact V6 repository original commitment differs')
   pin_matches(saved,original)
   copy_path=PurePosixPath(saved['locator']);report_path=PurePosixPath(previous['report']['locator'])
   require(saved['root']==previous['report']['root']=='control' and copy_path.parent==report_path.parent and copy_path.name==PurePosixPath(original['locator']).name,'V6 saved copy is outside its recorded control bundle')
   kind='matching declared byte commitment; distinct repository-original and control-copy locators'
  links.append({'role':role,'v3_original_source_pin':original,'v7_saved_predecessor_pin':saved,'binding':kind})
 return links

def members(edges,relationship):return {e['source'] for e in edges if e['source_type']=='declaration_package' and e['relationship']==relationship}
def edge_key(edge):return enc(edge)
def registry(report,version):
 packages=report['declaration_packages'];censuses=report['completed_censuses'];edges=report['coverage_edges'];inv=report['inventory']
 ids=[p['id'] for p in packages];cids=[c['id'] for c in censuses]
 require(len(ids)==len(set(ids))==76 and len(cids)==len(set(cids))==version+3,'Package or census identity/count differs')
 keys=[(e['source_type'],e['source'],e['census'],e['relationship']) for e in edges]
 require(len(keys)==len(set(keys))==115,'Duplicate/missing exact coverage edge')
 require(dict(Counter(e['relationship'] for e in edges))==inv['relationships'],'Relationship inventory differs')
 require(same([inv[k] for k in ('declaration_packages','coverage_edges','completed_censuses','metadata_only_qualified_packages','unresolved_declaration_packages')],[76,115,version+3,version,63-version]),'Registry count contract differs')
 require(len(members(edges,'unresolved_locator'))==63-version and len(members(edges,'metadata_membership_only'))==version,'Distinct declaration membership differs')
 for pid in ids:
  selected=[e for e in edges if e['source_type']=='declaration_package' and e['source']==pid]
  require(selected and (not any(e['relationship']=='unresolved_locator' for e in selected) or all(e['relationship']=='unresolved_locator' for e in selected)),'Conflicting or missing declaration disposition')
 require(all(e['source'] in set(ids) for e in edges if e['source_type']=='declaration_package'),'Foreign declaration edge')

def transition(old_edges,new_edges,expected=None):
 old={edge_key(e):e for e in old_edges};new={edge_key(e):e for e in new_edges}
 removed=[old[k] for k in old.keys()-new.keys()];added=[new[k] for k in new.keys()-old.keys()]
 require(len(removed)==len(added)==1,'Expected exactly one replaced edge')
 before,after=removed[0],added[0]
 require(before['source_type']==after['source_type']=='declaration_package' and before['source']==after['source'] and before['relationship']=='unresolved_locator' and before['census'] is None and after['relationship']=='metadata_membership_only','Not one unresolved-to-metadata transition')
 if expected is not None:require((after['source'],after['census'])==expected,'Fixed producer declaration/census identity differs')
 for k in ('fresh_observations','new_provider_votes','tools_off_eligible_records','capacity_released'):require(zero(after[k]),'Metadata edge promoted into new evidence')
 require(after['physical_contact_cardinality'] is None and after['native_admission']=='not_replayed' and after['scoring']=='not_replayed' and after['observed_leaf_coverage']=='not_established','Metadata qualification scope changed')
 return after

def preserve_namespaces(previous,current,census):
 require(len(current)==len(previous)+1 and same(current[:-1],previous) and current[-1]['id']==census,'Prior completed namespaces were replaced, dropped or reordered')

def v3_exports(value,spec,inputs):
 report,terminal,recipe=value['report'],value['terminal'],value['recipe']
 require(report['independent_vote_total'] is None and report['physical_contact_cardinality'] is None and report['current_admission']=='not_replayed','v3 null/admission scope changed')
 require(report['scoring_performed'] is False and report['human_labels_opened'] is False and report['full_goal_complete'] is False,'v3 scope promoted')
 for obj in (report,terminal):require(zero(obj['historical_readers_executed']) and zero(obj['private_ledgers_decoded']),'Historical reader or private decoding reported')
 require(same(report['source_pins'],recipe['sources']) and same(report['registry_inventory'],terminal['registry_inventory']),'v3 source/terminal inventory differs')
 cohorts={r['id']:r for r in report['cohorts']}
 require(len(report['cohorts'])==len(cohorts)==9 and set(cohorts)==set(spec)==IDS and terminal['cohorts_reused']==9,'Exact nine saved cohort exports required')
 for cid,row in cohorts.items():
  require(set(spec[cid])=={'report','private'},'Cohort copy roles differ')
  copied=inputs.read(spec[cid]['report'],json_value=True);inputs.read(spec[cid]['private'])
  require(row['commitments']['report_sha256']==spec[cid]['report']['sha256'] and row['commitments']['private_sha256']==spec[cid]['private']['sha256'],'Cohort copy commitment differs')
  require(same(copied,row['report']) and same(row['counts'],report['cohort_counts'][cid]),'Inline/copy cohort report differs')
  require(row['execution']=='opaque_saved_export_reuse','v3 export execution scope differs')
 packages=report['declaration_packages'];require(len(packages)==len({p['id'] for p in packages})==76,'v3 declaration identity differs')
 for package in packages:
  require(zero(package['additional_observed_votes_from_declaration']),'v3 declaration adds observed votes')
  edges=package['coverage_edges'];require(edges and all(e['source_type']=='declaration_package' and e['source']==package['id'] for e in edges),'v3 disposition edge ownership differs')
  keys=[(e['source_type'],e['source'],e['census'],e['relationship']) for e in edges];require(len(keys)==len(set(keys)),'v3 duplicate disposition edge')
  for relation in ('unresolved_locator','metadata_membership_only'):require((package['status']==relation)==any(e['relationship']==relation for e in edges),'v3 per-declaration status conflicts with edges')
 require(sum(p['status']=='unresolved_locator' for p in packages)==57 and sum(p['status']=='metadata_membership_only' for p in packages)==6,'v3 base dispositions differ')
 return [edge for p in packages for edge in p['coverage_edges']]

def verify(config,roots):
 require(set(config)=={'schema','bundles','cohort_exports'} and config['schema']=='saved_census_reconciliation_inputs_v1','Unknown input manifest')
 require(set(config['bundles'])==set(POLICIES),'Exact v3/v7-v9/three-metadata bundle set required')
 inputs=Inputs(roots);values={name:bundle(name,spec,inputs) for name,spec in config['bundles'].items()}
 old_edges=v3_exports(values['v3'],config['cohort_exports'],inputs);base_declarations=values['v3']['report']['declaration_packages'];summaries=[];v6_links=[]
 for version,key in ((7,'v14'),(8,'v13'),(9,'pilot')):
  name=f'v{version}';value=values[name];report=value['report'];registry(report,version)
  declared=[{k:v for k,v in p.items() if k not in ('coverage_edges','status','additional_observed_votes_from_declaration')} for p in base_declarations]
  require(same(declared,report['declaration_packages']),'Original declaration/copy provenance changed')
  edges=report['coverage_edges'];comparable=[e for e in edges if e['source_type']=='declaration_package'] if version==7 else edges
  replacement=transition(old_edges,comparable,TRANSITIONS[version][:2]);census=replacement['census'];old_edges=edges
  prior=value['recipe']['predecessor'];binding=value['recipe'][{7:'v14',8:'v13',9:'pilot'}[version]]
  require(same(report[f'historical_predecessor_v{version-1}']['pins'],prior),'Saved predecessor provenance differs from recipe')
  metadata=values[key]
  qualified=report[TRANSITIONS[version][2]]
  require(qualified['id']==census and same(qualified['pins'],binding) and same(qualified['counts'],replacement['metadata_counts']) and zero(qualified['fresh_observations']),'Qualified metadata binding differs')
  for role,local_role in (('report','report'),('receipt','terminal'),('recipe','recipe'),('implementation','implementation'),('private_ledger','private_ledger')):pin_matches(binding[role],metadata['pins'][local_role])
  if version>7:
   previous=values[f'v{version-1}']
   preserve_namespaces(previous['report']['completed_censuses'],report['completed_censuses'],census)
   for role,local_role in (('report','report'),('receipt','terminal'),('recipe','recipe'),('implementation','implementation'),('private_ledger','private_ledger')):pin_matches(prior[role],previous['pins'][local_role])
  else:
   source=values['v3']['report']['source_pins']
   v6_links=bridge_v6(prior,source)
  matched=[c for c in report['completed_censuses'] if c['id']==census];require(len(matched)==1,'Added census namespace missing')
  for role,local_role in (('report','report'),('receipt','terminal'),('recipe','recipe')):pin_matches(matched[0][role],metadata['pins'][local_role])
  require(metadata['report']['partition']=='train' and metadata['report']['physical_contact_cardinality'] is None,'Metadata partition/null scope differs')
  expected={'v14':(44,22,2,176),'v13':(44,22,2,88),'pilot':(4,4,2,16)}[key]
  require(same([metadata['report'][k] for k in ('items','groups','candidates','planned_cells')],list(expected)) and same(metadata['terminal']['planned_cells'],expected[-1]),'Saved metadata geometry differs')
  for k in ('native_admission_replays','semantic_admission_replays','scoring_calls','compiler_calls','tools_off_eligible_records','capacity_released'):require(zero(metadata['report'][k]),'Metadata report promoted to execution evidence')
  for k in ('labels_opened','score_projections_opened','confirmation_opened','candidate_promoted','full_goal_complete'):require(metadata['report'][k] is False,'Metadata privacy/admission scope changed')
  if key=='pilot':require(metadata['report']['scope_metadata_rows']==24 and metadata['report']['logical_candidate_item_conditions']==8 and metadata['report']['preparation_only_cells']==metadata['terminal']['preparation_only_cells']==8,'Pilot metadata/preparation distinction differs')
  summaries.append({'registry_version':version,'inventory':report['inventory'],'unresolved_to_metadata_only':1,'report_sha256':value['pins']['report']['sha256']})
  base_declarations=report['declaration_packages']
 require(summaries[-1]['inventory']['unresolved_declaration_packages']==54,'54 unresolved declarations must remain')
 inputs.stable()
 return {'schema':'saved_census_reconciliation_report_v2','registries':summaries,'v3_v6_provenance_links':v6_links,'v3_cohort_exports_verified':9,'final_unresolved_declarations':54,'independent_vote_total':None,'physical_contact_cardinality':None,'new_provider_votes':0,'historical_readers_executed':0,'private_ledgers_decoded':0,'opaque_private_bytes_hashed':True,'evidence_scope':'saved-output hashes and metadata consistency only; no historical requalification','limitations':['Overlapping namespaces/edges and reused copies are not independent votes or contacts.','Original locators remain distinct from the configured retention-copy locations.','The V6 bridge compares declared commitments in pinned metadata; it does not open or authenticate those original V6 recipe/source paths.','Not a global census, source authenticity, native admission, tools-off, human-validity, settlement, capacity-release or writer-quiescence proof.','Private metadata ledger bytes are hashed, not decoded; no pointers are traversed into raw held bodies.']}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--manifest-sha256',required=True);ap.add_argument('--root',action='append',default=[],metavar='NAME=PATH');ap.add_argument('--output-root',type=Path,required=True);args=ap.parse_args()
 raw=args.manifest.read_bytes();require(sha(raw)==args.manifest_sha256,'Manifest hash differs');roots={}
 for item in args.root:
  name,path=item.split('=',1);require(name not in roots,'Duplicate root');roots[name]=Path(path)
 out=args.output_root.resolve();require(not out.exists() and all(not out.is_relative_to(p.resolve()) and not p.resolve().is_relative_to(out) for p in roots.values()),'Fresh disjoint output required')
 source=Path(__file__).read_bytes();result=verify(parse(raw),roots);require(Path(__file__).read_bytes()==source and args.manifest.read_bytes()==raw,'Verifier/manifest changed')
 result.update(manifest_sha256=sha(raw),verifier_source_sha256=sha(source),source_file_checks_not_loaded_code_authentication=True)
 out.mkdir(parents=True,exist_ok=False)
 with (out/'reconciliation.json').open('xb') as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
 print(json.dumps({'state':'saved_metadata_verified','final_unresolved_declarations':54,'report_sha256':sha(enc(result))}))
if __name__=='__main__':main()
