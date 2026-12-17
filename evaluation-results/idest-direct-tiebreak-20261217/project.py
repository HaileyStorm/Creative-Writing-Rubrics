"""Publish the aggregate-only projection of the pinned IDEST tie-break analysis."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

PIN = 'df4ec7e6ea7eecee0990c97dc6bd625430da51f80da9d819e3ec00a020270ab8'
METHODS = ('direct', 'projection', 'direct_then_projection', 'inverse_words')

def project(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError('Source aggregate differs')
    src = json.loads(raw)
    groups = src['per_language']
    if len(groups) != 6 or sum(x['cases'] for x in groups.values()) != 70:
        raise ValueError('Unexpected inventory')
    means = {m: sum(Fraction(row['credits'][m]) for row in groups.values()) / 6 for m in METHODS}
    if means['direct_then_projection'] - means['direct'] != Fraction(src['equal_language_delta']):
        raise ValueError('Inconsistent tie-break delta')
    return {'policy':src['policy'], 'source_aggregate_sha256':PIN, 'cases':src['cases'],
            'planned':src['planned'], 'per_language':groups,
            'equal_language_credit':{m:float(v) for m,v in means.items()},
            'equal_language_delta':src['equal_language_delta'],
            'bootstrap_seed':src['bootstrap_seed'], 'bootstrap_usable':src['bootstrap_usable'],
            'bootstrap_interval':src['bootstrap_interval'], 'limits':src['limits']}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    print(json.dumps(project(args.source), indent=2, sort_keys=True))
