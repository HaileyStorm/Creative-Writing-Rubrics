"""Invented saved exports; opaque poison bytes must never be decoded."""
import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import verify_saved_v2 as v

def fixture(root):
 def put(name,raw):
  path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  return {'root':'copies','locator':name,'sha256':v.sha(raw),'bytes':len(raw)}
 source={};bundles={}
 def make(name,report,recipe,inventory=False):
  implementation=('invented source '+name).encode();source[name]=v.sha(implementation)
  roles={'implementation':put(name+'/source.py',implementation),'recipe':put(name+'/recipe.json',v.enc(recipe))}
  rk='recipe_file_sha256' if inventory else 'recipe_sha256';report.update(policy=v.POLICIES[name],implementation_sha256=source[name]);report[rk]=roles['recipe']['sha256']
  if name!='v3':roles['private_ledger']=put(name+'/private',b'\xff opaque ledger poison');report['private_ledger_sha256']=roles['private_ledger']['sha256']
  roles['report']=put(name+'/report.json',v.enc(report));terminal={'policy':report['policy'],'state':'completed','report_sha256':roles['report']['sha256'],'implementation_sha256':source[name],rk:roles['recipe']['sha256']}
  if inventory:terminal.update(dry_run=False,inventory=report['inventory'],provider_calls_made=0,new_provider_votes=0,private_ledger_sha256=report['private_ledger_sha256'])
  else:
   terminal.update(output_written=True,provider_calls=0,new_votes=0)
   if name=='v3':terminal.update(cohorts_reused=9,registry_inventory=report['registry_inventory'],historical_readers_executed=0,private_ledgers_decoded=0)
   else:
    terminal.update(planned_cells=report['planned_cells'],private_ledger_sha256=report['private_ledger_sha256'])
    if name=='pilot':terminal['preparation_only_cells']=8
  roles['terminal']=put(name+'/terminal.json',v.enc(terminal));bundles[name]=roles;return roles
 def original(pin):return {**pin,'root':'original_not_read','locator':'historical/'+pin['locator']}
 policies=['unresolved_locator']*57+['metadata_membership_only']*6+['mapped_scope']*13
 packages=[{'id':f'invented-{n}'} for n in range(76)]
 for n,version in enumerate((7,8,9)):packages[n]['id']=v.TRANSITIONS[version][0]
 edges=[{'source_type':'declaration_package','source':p['id'],'relationship':policies[n],'census':None if n<57 else 'base0'} for n,p in enumerate(packages)]
 edges += [{'source_type':'original_reference','source':f'reference-{n}','relationship':'inherited_reference','census':'base0'} for n in range(39)]
 cohorts={};rows=[]
 for cid in sorted(v.IDS):
  report={'invented_count':3};rp=put('cohorts/'+cid+'/report.json',v.enc(report));pp=put('cohorts/'+cid+'/private',b'\xff PROTECTED poison')
  cohorts[cid]={'report':rp,'private':pp};rows.append({'id':cid,'counts':{'invented_count':3},'report':report,'execution':'opaque_saved_export_reuse','commitments':{'report_sha256':rp['sha256'],'private_sha256':pp['sha256']}})
 dummy={r:{'root':'control','locator':'historical/census-registry-v6-001/'+{'report':'registry.json','receipt':'terminal.json','recipe':'registry-v6.recipe.json','implementation':'registry_v6.py','private_ledger':'private-ledger.json'}[r],'sha256':str(n)*64,'bytes':1} for n,r in enumerate(('report','receipt','recipe','implementation','private_ledger'))}
 for role in ('recipe','implementation'):dummy[role].update({k:v.V6_ORIGINALS[role][k] for k in ('sha256','bytes')})
 source_pins={key:dummy[role] for key,role in [('registry_report','report'),('registry_terminal','receipt')]}
 source_pins.update(registry_recipe=dict(v.V6_ORIGINALS['recipe']),registry_implementation=dict(v.V6_ORIGINALS['implementation']))
 base=[{**p,'coverage_edges':[edges[n]],'status':policies[n],'additional_observed_votes_from_declaration':0} for n,p in enumerate(packages)]
 report={'cohorts':rows,'cohort_counts':{r['id']:r['counts'] for r in rows},'declaration_packages':base,'registry_inventory':{'declaration_packages':76},'source_pins':source_pins,'provider_calls':0,'new_votes':0,'historical_readers_executed':0,'private_ledgers_decoded':0,'independent_vote_total':None,'physical_contact_cardinality':None,'current_admission':'not_replayed','scoring_performed':False,'human_labels_opened':False,'full_goal_complete':False}
 make('v3',report,{'policy':v.POLICIES['v3'],'sources':source_pins})
 for name,geo in [('v14',(44,22,2,176)),('v13',(44,22,2,88)),('pilot',(4,4,2,16))]:
  metadata=dict(zip(('items','groups','candidates','planned_cells'),geo));metadata.update(partition='train',physical_contact_cardinality=None,provider_calls=0,new_votes=0)
  metadata.update({k:0 for k in ('native_admission_replays','semantic_admission_replays','scoring_calls','compiler_calls','tools_off_eligible_records','capacity_released')});metadata.update({k:False for k in ('labels_opened','score_projections_opened','confirmation_opened','candidate_promoted','full_goal_complete')})
  if name=='pilot':metadata.update(scope_metadata_rows=24,logical_candidate_item_conditions=8,preparation_only_cells=8)
  make(name,metadata,{'policy':v.POLICIES[name]})
 censuses=[{'id':f'base{n}'} for n in range(9)];previous=dummy
 for version,key in ((7,'v14'),(8,'v13'),(9,'pilot')):
  census=v.TRANSITIONS[version][1];edge={**edges[version-7],'relationship':'metadata_membership_only','census':census,'metadata_counts':{'invented_count':1},'fresh_observations':0,'new_provider_votes':0,'tools_off_eligible_records':0,'capacity_released':0,'physical_contact_cardinality':None,'native_admission':'not_replayed','scoring':'not_replayed','observed_leaf_coverage':'not_established'};edges[version-7]=edge
  binding={k:original(bundles[key][role]) for k,role in [('report','report'),('receipt','terminal'),('recipe','recipe'),('implementation','implementation'),('private_ledger','private_ledger')]}
  censuses.append({'id':census,**{k:binding[k] for k in ('report','receipt','recipe')}})
  inv={'declaration_packages':76,'coverage_edges':115,'completed_censuses':version+3,'metadata_only_qualified_packages':version,'unresolved_declaration_packages':63-version,'relationships':dict(v.Counter(e['relationship'] for e in edges))}
  report={'declaration_packages':packages,'completed_censuses':list(censuses),'coverage_edges':list(edges),'inventory':inv,'provider_calls_made':0,'new_provider_votes':0,f'historical_predecessor_v{version-1}':{'pins':previous}}
  report[v.TRANSITIONS[version][2]]={'id':census,'pins':binding,'counts':edge['metadata_counts'],'fresh_observations':0}
  recipe={'policy':v.POLICIES[f'v{version}'],'predecessor':previous,{7:'v14',8:'v13',9:'pilot'}[version]:binding}
  roles=make(f'v{version}',report,recipe,inventory=True);previous={k:original(roles[role]) for k,role in [('report','report'),('receipt','terminal'),('recipe','recipe'),('implementation','implementation'),('private_ledger','private_ledger')]}
 return {'schema':'saved_census_reconciliation_inputs_v1','bundles':bundles,'cohort_exports':cohorts},source

class Saved(unittest.TestCase):
 def test_documented_v6_copy_bridge_preserves_both_locators_and_rejects_drift(self):
  source={'registry_report':{'root':'control','locator':'historical/v6/registry.json','sha256':'a'*64,'bytes':12},'registry_terminal':{'root':'control','locator':'historical/v6/terminal.json','sha256':'b'*64,'bytes':13},'registry_recipe':dict(v.V6_ORIGINALS['recipe']),'registry_implementation':dict(v.V6_ORIGINALS['implementation'])}
  prior={'report':source['registry_report'],'receipt':source['registry_terminal']}
  for role in ('recipe','implementation'):prior[role]={**v.V6_ORIGINALS[role],'root':'control','locator':'historical/v6/'+Path(v.V6_ORIGINALS[role]['locator']).name}
  links=v.bridge_v6(prior,source);recipe=next(x for x in links if x['role']=='recipe')
  self.assertNotEqual(recipe['v3_original_source_pin']['locator'],recipe['v7_saved_predecessor_pin']['locator'])
  prior['recipe']['sha256']='f'*64
  with self.assertRaisesRegex(ValueError,'commitment differs'):v.bridge_v6(prior,source)
  prior['recipe']['sha256']=v.V6_ORIGINALS['recipe']['sha256'];prior['recipe']['locator']='elsewhere/registry-v6.recipe.json'
  with self.assertRaisesRegex(ValueError,'outside its recorded'):v.bridge_v6(prior,source)
 def test_one_resolved_path_cannot_adopt_changed_commitment(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);path=root/'metadata';path.write_bytes(b'before');reader=v.Inputs({'copies':root})
   def pin(raw):return {'root':'copies','locator':'metadata','sha256':v.sha(raw),'bytes':len(raw)}
   reader.read(pin(b'before'));path.write_bytes(b'after')
   with self.assertRaisesRegex(ValueError,'Conflicting commitments'):reader.read(pin(b'after'))
 def test_full_saved_outputs_and_opaque_ledgers(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);config,sources=fixture(root)
   with patch.object(v,'SOURCE_PINS',sources):result=v.verify(config,{'copies':root})
   self.assertEqual(result['final_unresolved_declarations'],54);self.assertIsNone(result['independent_vote_total']);self.assertIsNone(result['physical_contact_cardinality']);self.assertEqual(result['private_ledgers_decoded'],0)
   inputs=v.Inputs({'copies':root})
   with patch.object(v,'SOURCE_PINS',sources):value=v.bundle('v3',config['bundles']['v3'],inputs)
   packages=value['report']['declaration_packages'];packages[0]['additional_observed_votes_from_declaration']=1
   with self.assertRaisesRegex(ValueError,'adds observed votes'):v.v3_exports(value,config['cohort_exports'],inputs)
   packages[0]['additional_observed_votes_from_declaration']=0;packages[0]['status'],packages[57]['status']=packages[57]['status'],packages[0]['status']
   with self.assertRaisesRegex(ValueError,'status conflicts'):v.v3_exports(value,config['cohort_exports'],inputs)
 def test_tampered_supplied_bytes_fail_before_decode(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);config,sources=fixture(root);(root/'v9/report.json').write_bytes(b'\xff poison never decode')
   with patch.object(v,'SOURCE_PINS',sources),self.assertRaisesRegex(ValueError,'Pinned saved bytes'):v.verify(config,{'copies':root})
 def test_transition_rejects_silent_scope_upgrade(self):
  old={'source_type':'declaration_package','source':'invented','relationship':'unresolved_locator','census':None}
  new={**old,'relationship':'metadata_membership_only','census':'new','fresh_observations':1,'new_provider_votes':0,'tools_off_eligible_records':0,'capacity_released':0,'physical_contact_cardinality':None,'native_admission':'not_replayed','scoring':'not_replayed','observed_leaf_coverage':'not_established'}
  with self.assertRaisesRegex(ValueError,'promoted'):v.transition([old],[new])
  new['fresh_observations']=0;target,census,_=v.TRANSITIONS[7];old['source']=new['source']=target
  with self.assertRaisesRegex(ValueError,'Fixed producer'):v.transition([old],[new],(target,census))
  with self.assertRaisesRegex(ValueError,'replaced'):v.preserve_namespaces([{'id':'old'}],[{'id':'renamed'},{'id':census}],census)

if __name__=='__main__':unittest.main()
