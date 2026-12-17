"""Add recent matched readability, playability and reader-level comparisons."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

PINS={
 'previous':'cffe30f828ac9c628045c925f952dc7affb94180cf0dd3fcce224e6cb9769683',
 'clear':'ce8ff41a68656736a661768c6c1331e4e89cd9e54971249581df66395a0ac796',
 'clear_pair':'45fb08f5f98e822ee2af36bfd76f329f1939697a30db2fcb11fd3aadd87b118e',
 'ludic':'926c609ecd5b3a8954fde3706770528aae9a629899c19a9681cf2f9194dce7ef',
 'readers':'771d006e48d0cdc3d8f4f11038f197ef0007434b58ba6de76bf9f7563a908f18',
}

def read(path,key):
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=PINS[key]: raise ValueError('Changed source: '+key)
    return data

def credit(agree,tie,total): return (agree+tie/2)/total
def check(value,expected):
    if not math.isclose(value,expected,rel_tol=0,abs_tol=1e-12): raise ValueError('Credit differs')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evaluation-root',type=Path,required=True)
    root=p.parse_args().evaluation_root.resolve()
    prev=root/'competitor-interim-20261214/benchmark_index_v28.py'
    read(prev,'previous')
    prior=json.loads(subprocess.run([sys.executable,str(prev),'--evaluation-root',str(root)],
                                    capture_output=True,check=True).stdout)
    if prior['schema']!='cwr_selected_competitor_index_v28': raise ValueError('Previous index differs')
    clear=json.loads(read(root/'hbq-clear-literary-readability-20261216/aggregate.json','clear'))
    pair=json.loads(read(root/'hbq-clear-literary-readability-20261216/pairwise-aggregate.json','clear_pair'))
    ludic=json.loads(read(root/'hbq-ludic-pairwise-development-20261216/aggregate.json','ludic'))
    readers=json.loads(read(root/'hbq-poetry-sensory-reader-20261216/individual-reader-aggregate-v1.json','readers'))
    if (clear['planned'],clear['completed'],clear['common'],clear['strict_reference_pairs'],clear['reference_ties'],clear['practical_screen_met'])!=(30,30,30,435,0,False):
        raise ValueError('CLEAR coverage differs')
    for row in clear['methods'].values():
        c=row['pair_counts']
        if sum(c.values())!=435: raise ValueError('CLEAR partition differs')
        check(row['pair_credit'],credit(c['match'],c['tie'],435))
    if (pair['planned_pairs'],pair['stable_strict_pairs'],pair['dispositions']['order_disagreement'],pair['screen_met'])!=(15,13,2,False):
        raise ValueError('CLEAR pairwise coverage differs')
    for row in pair['primary_methods'].values():
        c=row['pair_counts']
        if sum(c.values())!=13: raise ValueError('CLEAR pairwise partition differs')
        check(row['credit'],credit(c['match'],c['tie'],13))
    if (ludic['planned_pairs'],ludic['strict_common_pairs'],ludic['native_receipts_replayed'],ludic['exploratory_screen_met'])!=(17,12,34,False):
        raise ValueError('Playability coverage differs')
    if sum(ludic['exclusions'].values())+12!=17: raise ValueError('Playability missingness differs')
    for name,c in ludic['partitions'].items():
        if sum(c.values())!=12: raise ValueError('Playability partition differs')
        check(ludic['pair_credit'][name],credit(c['agree'],c['tie'],12))
    if (readers['planned_poems'],readers['planned_readers'],readers['readers_with_strict_pairs'],readers['possible_reader_pairs'])!=(27,51,51,17901):
        raise ValueError('Individual reader coverage differs')
    n=readers['pooled']['cwr']['n']
    if n+readers['reader_ties']+readers['missing_reader_pair_slots']+readers['strict_slots_excluded_for_missing_peers']!=17901:
        raise ValueError('Individual reader denominator differs')
    for row in readers['pooled'].values():
        if row['n']!=n or row['agree']+row['ties']+row['oppose']!=n: raise ValueError('Reader partition differs')
        check(row['credit'],credit(row['agree'],row['ties'],n))
    result={'schema':'cwr_selected_competitor_index_v29','base_index_v28':prior,
      'clear_readability':{'source_sha256':PINS['clear'],'values':clear,
          'limitations':'Teacher-estimated reading ease on selected literary excerpts; not student reading outcomes.'},
      'clear_pairwise':{'source_sha256':PINS['clear_pair'],'values':pair,
          'limitations':'Post-outcome development; stable-order subset excludes disagreements from its primary.'},
      'playability_pairwise':{'source_sha256':PINS['ludic'],'values':ludic,
          'limitations':'Small same-source development set with previously exposed expert means.'},
      'individual_reader_imagery':{'source_sha256':PINS['readers'],'values':readers,
          'limitations':'Same 27 poems and readers as v28; peer mean uses many more ratings than a model prediction.'},
      'scope':'Selected source-bound comparisons, not a complete benchmark or pooled leaderboard.',
      'limits':'Checks public aggregate arithmetic, not individual source records, native calls or independent confirmation.'}
    sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())

if __name__=='__main__': main()
