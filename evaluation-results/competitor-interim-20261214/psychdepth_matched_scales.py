"""Derive anonymous matched score-distribution counts from saved PsychDepth predictions."""
from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
import sys
from pathlib import Path

VIS = Path(sys.argv[1]).resolve()
STUDY = VIS / 'psychdepth-practical-20261208'
MANIFEST = '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'
QUEUE = '01d42a591297d1826e0ea8fe5be4538df0f863639a2323db5ebba23a746c8736'
DIMENSIONS = ('authenticity', 'emotion_provoking', 'empathy', 'engagement', 'narrative_complexity')

def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected: raise ValueError('Input hash differs: ' + path.name)
    return json.loads(raw)

def main():
    manifest = read(STUDY / 'verified-predictions/manifest-known-through-061.json', MANIFEST)
    queue = read(VIS / 'psychdepth-cohort-freeze-20261203/frozen-cohort-v1/queue.json', QUEUE)
    entries = manifest['records']
    cases = {x['ordinal']: x for x in queue['entries']}
    if len(entries) != 53 or len(cases) != len(queue['entries']): raise ValueError('Cohort differs')
    grouped = defaultdict(list)
    seen = set()
    for entry in entries:
        n = entry['case']
        if n in seen or n not in cases: raise ValueError('Duplicate or missing case')
        seen.add(n)
        path = STUDY / f'verified-predictions/case-{n:03d}.json'
        raw = path.read_bytes()
        if len(raw) != entry['bytes'] or sha(raw) != entry['sha256']: raise ValueError('Prediction differs')
        record = json.loads(raw)
        if record['case'] != n: raise ValueError('Case identity differs')
        components = record['pds_components']
        if (set(components) != set(DIMENSIONS) or
            any(type(v) is not int or not 1 <= v <= 5 for v in components.values())):
            raise ValueError('PDS components differ')
        pds = Fraction(record['pds'])
        cwr = Fraction(record['cwr'])
        if pds != Fraction(sum(components.values()), 5) or not 0 <= cwr <= 100:
            raise ValueError('Scales differ')
        grouped[cases[n]['premise_id']].append((cwr, pds))
    values = [item for group in grouped.values() for item in group]
    pairs = [pair for group in grouped.values() for pair in combinations(group, 2)]
    if len(values) != 53 or len(grouped) != 10 or len(pairs) != 120:
        raise ValueError('Matched scope differs')
    def distribution(index, low, high):
        vals = [row[index] for row in values]
        edge = Fraction(high-low, 10)
        return {'exact_floor': sum(v == low for v in vals), 'exact_ceiling': sum(v == high for v in vals),
                'near_floor_10pct': sum(v <= low + edge for v in vals),
                'near_ceiling_10pct': sum(v >= high - edge for v in vals),
                'same_premise_pair_ties': sum(a[index] == b[index] for a, b in pairs),
                'all_story_pair_ties': sum(a[index] == b[index] for a, b in combinations(values, 2)),
                'minimum': float(min(vals)), 'maximum': float(max(vals))}
    result = {'policy': 'psychdepth_matched_score_distribution_v1', 'planned_stories': 61,
              'matched_stories': 53, 'premises': 10, 'same_premise_pairs': 120,
              'all_story_pairs': 1378, 'manifest_sha256': MANIFEST, 'queue_sha256': QUEUE,
              'cwr_0_to_100': distribution(0, 0, 100), 'pds_composite_1_to_5': distribution(1, 1, 5),
              'limits': ['Both scores come from the same previously exposed complete-case panel.',
                         'PDS is a single-model five-dimension adaptation; its composite is not the full CWR construct.',
                         'Endpoint occupancy and ties describe scale use, not validity, causation or independent confirmation.',
                         'A retained manifest and hashes bind outputs, not historical backend authenticity.'],
              'reader_values_opened': False, 'new_model_calls': False}
    if result['cwr_0_to_100']['same_premise_pair_ties'] != 0 or result['pds_composite_1_to_5']['same_premise_pair_ties'] != 34:
        raise ValueError('Previously published tie counts differ')
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    sys.stdout.buffer.write(raw)

if __name__ == '__main__': main()
