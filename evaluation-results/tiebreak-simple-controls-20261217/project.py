"""Project two hash-pinned retrospective aggregate files without private rows."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

PINS = ('aaef06272957e81c945dac823ef329e1b1653a9e5399ab89a2c08e0c36c18869',
        '6f1664596592b313c18112b3c61e751359898d7270978881d12dd271ce4588f0')

def read(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError('Changed source aggregate')
    return json.loads(raw)

def project(idest, clear):
    a, b = read(idest, PINS[0]), read(clear, PINS[1])
    if a['cases'] != 70 or b['cases'] != 30 or b['strict_pairs'] != 435 or len(a['per_language']) != 6:
        raise ValueError('Unexpected sample')
    means = {m:sum(Fraction(r['credits'][m]) for r in a['per_language'].values()) / 6
             for m in ('direct', 'direct_then_projection', 'direct_then_inverse_words')}
    if means['direct_then_projection']-means['direct_then_inverse_words'] != Fraction(a['equal_language_delta_vs_length_tiebreak']):
        raise ValueError('IDEST delta differs')
    for m, delta in b['hybrid_minus_controls'].items():
        if Fraction(b['credits']['direct_then_projection'])-Fraction(b['credits'][m]) != Fraction(delta):
            raise ValueError('CLEAR delta differs')
    return {'policy':'direct_tiebreak_simple_controls_v1','source_aggregate_sha256':list(PINS),
            'idest':{'cases':70,'per_language':a['per_language'], 'equal_language_credit':{k:float(v) for k,v in means.items()},
                     'projection_minus_length':a['equal_language_delta_vs_length_tiebreak'],
                     'bootstrap_interval':a['bootstrap_interval_vs_length_tiebreak'], 'bootstrap_usable':a['bootstrap_usable']},
            'clear':{'cases':30,'strict_pairs':435,'counts':b['counts'],'credits':b['credits'],
                     'projection_minus_controls':b['hybrid_minus_controls'],
                     'bootstrap_intervals':b['bootstrap_intervals_vs_controls'], 'bootstrap_usable':b['bootstrap_usable']}}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('idest',type=Path); parser.add_argument('clear',type=Path)
    args=parser.parse_args()
    print(json.dumps(project(args.idest,args.clear),indent=2,sort_keys=True))
