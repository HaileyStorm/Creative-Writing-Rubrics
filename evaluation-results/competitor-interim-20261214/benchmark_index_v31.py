"""Extend the selected index with the completed three-cohort comparisons."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

PINS = {
    'previous': '5b671bb5b9060396fe41003839adb5105dfe83f89d98abfd191ebdc64dc9602c',
    'remaining': '87074f44ab3ecf27f6899c7e42e38765051a35a612d7f9f51efccfd0ea484e77',
    'three_cohort': 'e2db9b862579e39eff4b2f111ce58c633c38285d3390de6e09e95facab2aa3e3',
    'individual': '03d4178165261d4b8b373d53fa0d7bc927e95acb4873b01af0a7c9403895ed1a',
}
def read(path,name):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PINS[name]:raise ValueError('Changed source: '+name)
    return raw
def partition(row,n,credit):
    if sum(row[k] for k in ('agree','tie','oppose'))!=n:raise ValueError('Pair partition differs')
    if not math.isclose(row[credit],(row['agree']+row['tie']/2)/n,rel_tol=0,abs_tol=1e-12):raise ValueError('Pair credit differs')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evaluation-root',type=Path,required=True)
    root=p.parse_args().evaluation_root.resolve()
    previous=root/'competitor-interim-20261214/benchmark_index_v30.py';read(previous,'previous')
    prior=json.loads(subprocess.run([sys.executable,str(previous),'--evaluation-root',str(root)],capture_output=True,check=True).stdout)
    if prior['schema']!='cwr_selected_competitor_index_v30':raise ValueError('Previous index differs')
    remaining=json.loads(read(root/'ludic-remaining-playability-20261217/aggregate.json','remaining'))
    combined=json.loads(read(root/'ludic-three-cohort-playability-20261217/aggregate.json','three_cohort'))
    expert=json.loads(read(root/'ludic-individual-105-playability-20261217/aggregate.json','individual'))
    if (remaining['planned'],remaining['matched'],combined['planned_cases'],combined['matched_cases'],expert['planned_cases'],expert['matched_cases'])!=(48,43,120,105,120,105):
        raise ValueError('Coverage differs')
    for obj in (remaining,combined):
        for view in obj['partitions'].values():
            n=view['strict_pairs']
            for row in view['methods'].values():partition(row,n,'credit')
    for new,old in (('third','pooled'),('third_same_generator','same_generator'),('third_different_generator','different_generator')):
        if combined['partitions'][new]!=remaining['partitions'][old]:raise ValueError('Remaining cohort does not reconcile')
    if (combined['partitions']['pooled']['strict_pairs'],combined['partitions']['pooled']['reference_ties'])!=(5170,290):
        raise ValueError('Combined human-pair accounting differs')
    if combined['partitions']['pooled']['strict_pairs']+combined['partitions']['pooled']['reference_ties']!=105*104//2:
        raise ValueError('Combined pair total differs')
    if remaining['screen']['status']!='fail' or remaining['screen']['checks']['same_generator_direct_not_below_cwr'] is not False:
        raise ValueError('Frozen screen differs')
    for mode in expert['results'].values():
        for view in mode.values():
            n=view['strict_common_slots']
            if view['co_rated_slots']!=view['human_ties']+view['peer_unavailable']+n:
                raise ValueError('Expert slot accounting differs')
            if sum(view['peer_minimum_counts'].values())!=n:raise ValueError('Peer support accounting differs')
            for row in view['methods'].values():
                partition(row,n,'pooled_credit')
                if not 0<=row['equal_expert_credit']<=1:raise ValueError('Expert credit out of range')
    old_expert=prior['individual_expert_playability']['values']['results']
    for mode in ('all_other_experts','same_pair_other_experts'):
        new,old=expert['results'][mode]['first_two'],old_expert[mode]
        if (new['strict_common_slots'],new['human_ties'])!=(old['strict_common_slots'],old['individual_expert_ties']):
            raise ValueError('Earlier expert denominators differ')
        if new['methods']!=old['methods']:raise ValueError('Earlier expert results differ')
    pooled=expert['results']['all_other_experts']['pooled']
    if (pooled['co_rated_slots'],pooled['human_ties'],pooled['strict_common_slots'],pooled['contributing_experts'])!=(4559,1104,3455,24):
        raise ValueError('Combined expert coverage differs')
    result={'schema':'cwr_selected_competitor_index_v31','base_index_v30':prior,
            'remaining_playability':{'source_sha256':PINS['remaining'],'values':remaining},
            'three_cohort_playability':{'source_sha256':PINS['three_cohort'],'values':combined},
            'three_cohort_individual_experts':{'source_sha256':PINS['individual'],'values':expert},
            'scope':'Selected source-bound comparisons; these three additions overlap earlier Ludic rows and each other.',
            'limits':'Public aggregate arithmetic only; equal-expert averages and intervals require private records. No native-call or provider authentication, independent confirmation, or pooled leaderboard.'}
    sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
