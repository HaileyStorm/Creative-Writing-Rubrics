"""Publish a checked aggregate-only CLEAR tie-break projection."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

PIN = 'e0403c95aa70fab7a804088d95724f8b1b09c536492644db28f6bdc73905e67c'

def project(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('Source aggregate differs')
    x = json.loads(raw)
    if x['cases'] != 30 or x['strict_pairs'] != 435:
        raise ValueError('Unexpected inventory')
    direct = Fraction(x['credits']['direct'])
    hybrid = Fraction(x['credits']['direct_then_projection'])
    if hybrid - direct != Fraction(x['hybrid_minus_direct']):
        raise ValueError('Inconsistent delta')
    return {**x, 'source_aggregate_sha256':PIN,
            'credits_float':{k:float(Fraction(v)) for k,v in x['credits'].items()}}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    print(json.dumps(project(parser.parse_args().source), indent=2, sort_keys=True))
