"""Project the checked private aggregate without individual scores or stories."""
import hashlib
import json
import sys
from pathlib import Path

PIN='3259df10baecc18ae1a8808275b75a11d4dd11d1cdd476905fdb5e39bb05480a'
raw=Path(sys.argv[1]).read_bytes()
if hashlib.sha256(raw).hexdigest()!=PIN: raise ValueError('Changed private aggregate')
x=json.loads(raw); a=x['analysis']
if (a['planned_cases'],a['common_available_cases'],a['pair_ordering']['pooled']['strict_pairs'],
    a['pair_ordering']['same_generator']['strict_pairs'],a['development_screen']['status']) != (36,29,377,80,'fail'):
    raise ValueError('Unexpected study counts')
distributions={section:{method:{k:v for k,v in value.items() if k!='exact_distribution'}
                        for method,value in a[section].items()}
               for section in ('instance_distributions','common_distributions','candidate_axis_distributions')}
result={'policy':'ludic_table_entry_public_aggregate_v1','source_aggregate_sha256':PIN,
        'plan_sha256':x['plan_sha256'],'replayed_native_receipts':x['replayed_native_receipts'],
        'model_arm_dispositions':x['model_arm_dispositions'],'distinct_eligible_expert_rater_keys':x['distinct_eligible_expert_rater_keys'],
        'analysis':{k:v for k,v in a.items() if k not in distributions} | distributions,
        'limitations':x['limitations']}
sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode())
