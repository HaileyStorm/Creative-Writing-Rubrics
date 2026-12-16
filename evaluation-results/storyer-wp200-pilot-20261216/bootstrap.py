"""Story-level resampling of the completed, source-bound StoryER development panel."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import random
import runpy

HERE = Path(__file__).resolve().parent


def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return raw

def sign(x):
    return (x > 0) - (x < 0)

def scores(rows):
    earned = [Fraction(), Fraction(), Fraction()]
    pairs = 0
    for a, b in combinations(rows, 2):
        ref = sign(a[3] - b[3])
        if not ref:
            continue
        pairs += 1
        for i in range(3):
            pred = sign(a[i] - b[i])
            earned[i] += Fraction(1, 2) if not pred else int(pred == ref)
    return [x / pairs for x in earned] if pairs else None

def percentile(values, q):
    values = sorted(values)
    p = (len(values) - 1) * q
    lo, hi = int(p), min(int(p) + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (p - lo)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-dir', type=Path, required=True)
    parser.add_argument('--source-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    study, source = args.study_dir, args.source_dir
    freeze = json.loads(read(study / 'predictions.private.json', 'f4a9cfe0d6dbc754cbf91b3966be444bc995381bc985da6d6850756f318a8941'))
    result = json.loads(read(study / 'analysis-v2.json', '8034f5abd7c6ea8ddba41dd5c7e3a92e6e91efdae36402aca0617dea792a3ae0'))
    read(HERE / 'extract_reference_v2.py', '559b51efab3dc08b4744cabd6c5260a2774b3bd1626c0abbb253386575854a92')
    reader = runpy.run_path(str(HERE / 'extract_reference_v2.py'))
    selected = [{'ordinal': c['ordinal'], 'source_sha256': c['source_sha256']} for c in freeze['cases']]
    reference = {x['ordinal']: x['reference_mean'] for x in reader['extract']((source / 'story_correlation.pinned.pkl').read_bytes(), selected)}
    rows = [(Fraction(str(c['cwr'])), Fraction(str(c['direct'])), Fraction(c['words']), Fraction(str(reference[c['ordinal']])))
            for c in freeze['cases'] if c['state'] == 'completed']
    if len(rows) != 11 or result['aggregate']['shared_strict_reference_pairs'] != 47:
        raise ValueError('Unexpected comparison membership')
    actual = scores(rows)
    if actual != [Fraction(29, 47), Fraction(35, 47), Fraction(32, 47)]:
        raise ValueError('Independent direct pair recount differs')
    rng = random.Random(20261216)
    draws = 10000
    values = {'cwr_minus_direct': [], 'cwr_minus_words': []}
    unavailable = 0
    for _ in range(draws):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        s = scores(sample)
        if s is None:
            unavailable += 1
            continue
        values['cwr_minus_direct'].append(float(s[0] - s[1]))
        values['cwr_minus_words'].append(float(s[0] - s[2]))
    result = {'policy': 'storyer_story_bootstrap_sensitivity_v1', 'planned_stories': 12, 'matched_stories': 11,
              'strict_reference_pairs': 47, 'bootstrap_draws': draws, 'seed': 20261216,
              'zero_strict_pair_draws': unavailable,
              'observed_credit': {'cwr': '29/47', 'direct': '35/47', 'words': '32/47'},
              'differences': {key: {'observed': float(actual[0] - actual[i]),
                  'conditional_percentile_95': [percentile(values[key], .025), percentile(values[key], .975)]}
                  for i, key in [(1, 'cwr_minus_direct'), (2, 'cwr_minus_words')]},
              'limitations': 'Story resampling conditions on these selected stories, stored source scores and fixed judgments; it is not a representative population or reader-uncertainty interval. Stories share reference readers and have provisional context links. The source-to-human-scale transformation is unknown. Case 32 is missing.'}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    print(json.dumps({'sha256': sha256(raw).hexdigest(), **result}))

if __name__ == '__main__': main()
