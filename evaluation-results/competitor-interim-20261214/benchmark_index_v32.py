"""Extend the selected comparison index with matched tie-break sensitivities."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

PINS = {
    'previous': 'dcf9ef11b8fa2a7f083477707191ed9a6fe8c8872de1478bba9b766e18582ce5',
    'idest': '43208ca4ca6cf30521414b4d1eb9bc4754b9a92fa2b5f61b6b3ecbe440f165ea',
    'clear': '102f82dcf734c5d2a6a2a8cf7ea817f28c538676493fc6e29c0247a170b31791',
    'controls': '22be0d8b75eedf3f8db2cf749d3fc29188cf493080be4669cea7fcfdba95031f',
}

def read(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[pin]:
        raise ValueError('Changed source: ' + pin)
    return raw

def check_counts(counts, credit, n):
    if sum(counts.get(k,0) for k in ('match','tie','opposite')) != n:
        raise ValueError('Pair partition differs')
    if Fraction(2*counts.get('match',0)+counts.get('tie',0),2*n) != Fraction(credit):
        raise ValueError('Pair credit differs')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root',type=Path,required=True)
    root=parser.parse_args().evaluation_root.resolve()
    previous=root/'competitor-interim-20261214/benchmark_index_v31.py'
    read(previous,'previous')
    prior=json.loads(subprocess.run([sys.executable,str(previous),'--evaluation-root',str(root)],capture_output=True,check=True).stdout)
    if prior['schema'] != 'cwr_selected_competitor_index_v31':
        raise ValueError('Previous index differs')
    ide=json.loads(read(root/'idest-direct-tiebreak-20261217/aggregate.json','idest'))
    clr=json.loads(read(root/'clear-direct-tiebreak-20261217/aggregate.json','clear'))
    controls=json.loads(read(root/'tiebreak-simple-controls-20261217/aggregate.json','controls'))
    if (ide['cases'],ide['planned'],clr['cases'],clr['strict_pairs']) != (70,72,30,435):
        raise ValueError('Unexpected sample')
    new=controls['idest']['per_language']
    if set(ide['per_language']) != set(new) or len(new) != 6:
        raise ValueError('Language inventory differs')
    for lang,old in ide['per_language'].items():
        row=new[lang]; n=row['strict_pairs']
        for key in ('direct','projection','direct_then_projection','inverse_words'):
            if row['counts'][key] != old['counts'][key] or row['credits'][key] != old['credits'][key]:
                raise ValueError('IDEST original partition differs')
        for method,counts in row['counts'].items():
            check_counts(counts,row['credits'][method],n)
    for method in ('direct','projection','direct_then_projection','inverse_words','flesch'):
        if controls['clear']['counts'][method] != clr['counts'][method] or controls['clear']['credits'][method] != clr['credits'][method]:
            raise ValueError('CLEAR original partition differs')
    for method,counts in controls['clear']['counts'].items():
        check_counts(counts,controls['clear']['credits'][method],435)
    mean=lambda m:sum(Fraction(row['credits'][m]) for row in new.values())/6
    if mean('direct_then_projection')-mean('direct_then_inverse_words') != Fraction(controls['idest']['projection_minus_length']):
        raise ValueError('IDEST contrast differs')
    for method,value in controls['clear']['projection_minus_controls'].items():
        if Fraction(controls['clear']['credits']['direct_then_projection'])-Fraction(controls['clear']['credits'][method]) != Fraction(value):
            raise ValueError('CLEAR contrast differs')
    result={'schema':'cwr_selected_competitor_index_v32','base_index_v31':prior,
            'idest_tiebreak':{'source_sha256':PINS['idest'],'values':ide},
            'clear_tiebreak':{'source_sha256':PINS['clear'],'values':clr},
            'tiebreak_simple_controls':{'source_sha256':PINS['controls'],'values':controls},
            'scope':'Selected source-bound comparisons; these retrospective rows reuse existing IDEST and CLEAR cases and are not new observations.',
            'limits':'Checks published aggregate arithmetic, not private source rows, provider authenticity, bootstrap recalculation or independent confirmation.'}
    sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())

if __name__=='__main__':main()
