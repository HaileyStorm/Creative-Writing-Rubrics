"""Project the published summary from four hash-verified local aggregates."""
import argparse
import hashlib
import json
from pathlib import Path

PINS = {
    'analysis': 'e9582bc74dc7721401a6e5c4f7027f0d9888d1c9a0c19a44a15ba15ae2e9199f',
    'resampling': '15721cea454c5fb62798409b436e467701c0868126b26fd8e372644a84d04f14',
    'pairs': 'e2666110c2c2d4e5c237b6de688269cae20b8d63ad429faf046c599a6c21132a',
    'controls': 'cbd42e8b099f7d263b4330eace24d0903b821d856d4d2c2d6db1b1c6dcf5c258',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in PINS:
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    data = {}
    for name, expected in PINS.items():
        raw = Path(getattr(args, name)).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f'{name} source hash differs')
        data[name] = json.loads(raw)
    a, r, p, c = (data[k] for k in ('analysis', 'resampling', 'pairs', 'controls'))
    if a['cohort']['complete_paired'] != 11 or p['pairs'] != 55 or c['items'] != 11:
        raise ValueError('Cohort or pair denominator differs')
    if r['defined'] + r['undefined'] != r['attempted']:
        raise ValueError('Resampling accounting differs')
    output = {'cohort': a['cohort'], 'primary': a['primary'], 'coverage': a['coverage'],
              'reference': a['reference'], 'pair_agreement': p['arms'],
              'resampling': {k: r[k] for k in ('attempted', 'defined', 'undefined', 'percentile_2_5_97_5')},
              'controls': {k: {'spearman_to_reader_mean': c['arms'][k]['spearman_to_reader_mean']}
                           for k in ('casefolded_type_token_ratio', 'word_count')}}
    print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
