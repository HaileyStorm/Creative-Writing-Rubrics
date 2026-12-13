"""Post-hoc direct-only availability sensitivity for the exposed novel pilot."""
import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('study_directory', type=Path)
HERE = parser.parse_args().study_directory.resolve()
RECOUNT = Path(__file__).resolve().with_name('recount.py')
FREEZE = 'b43c765dbe65aeafd1d3d8be3ef917bd0441926943c237c218318106ba62c5ba'
RECOUNT_SHA = '87e8f8e9377d44996e32a83666158d2c99c211982df2230ef5fcd6e605dc4dd1'
ANALYSIS_SHA = '198735e037ebc9dbd2d02eebd63a1568654ed6d816bb449746007a01116ad2f5'


def digest(b):
    return hashlib.sha256(b).hexdigest()


if digest(RECOUNT.read_bytes()) != RECOUNT_SHA:
    raise ValueError('published recount binding differs')
analysis_raw = (HERE / 'narradetect-reference-analysis-v1.json').read_bytes()
if digest(analysis_raw) != ANALYSIS_SHA:
    raise ValueError('published analysis binding differs')
analysis = json.loads(analysis_raw)
spec = importlib.util.spec_from_file_location('recount', RECOUNT)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
plan_raw = (HERE / 'narradetect-frozen-requests-v1' / 'plan.json').read_bytes()
freeze_raw = (HERE / 'narradetect-predictions-freeze-v1.json').read_bytes()
if digest(plan_raw) != r.PLAN_SHA or digest(freeze_raw) != FREEZE:
    raise ValueError('prediction or plan binding differs')
plan, frozen = json.loads(plan_raw), json.loads(freeze_raw)
r.validate_freeze(frozen, plan)
source = HERE / 'NarraDetect_Scalar_AllModels.original.csv'
if digest(source.read_bytes()) != r.SOURCE_SHA:
    raise ValueError('source binding differs')
wanted = {x['source_id']: x for x in frozen['cases']}
refs = {}
with source.open(encoding='utf-8-sig', newline='') as f:
    for row in csv.DictReader(f):
        key = row['ID']
        if key not in wanted:
            continue
        text = row['TEXT'].encode('utf-8')
        if key in refs or row['GENRE'] != wanted[key]['genre'] or {'bytes': len(text), 'sha256': digest(text)} != wanted[key]['artifact']:
            raise ValueError('selected source binding differs')
        refs[key] = {c: {d: r.rating(row[f'{c}_{d}']) for d in r.DIMENSIONS} for c in r.CODERS}
if set(refs) != set(wanted):
    raise ValueError('selected references incomplete')

result = {}
for dim in r.DIMENSIONS:
    counts = {'common': Counter(), 'cwr_unavailable': Counter()}
    exclusions = Counter()
    for genre in r.GENRES:
        rows = [x for x in frozen['cases'] if x['genre'] == genre]
        for a, b in itertools.combinations(rows, 2):
            for coder in r.CODERS:
                ha, hb = (refs[x['source_id']][coder][dim] for x in (a, b))
                da, db = a['direct'][dim], b['direct'][dim]
                if ha is None or hb is None or ha == 3 or hb == 3:
                    exclusions['reference_missing_or_unsure'] += 1
                elif ha == hb:
                    exclusions['reference_tie'] += 1
                elif da == 3 or db == 3:
                    exclusions['direct_unsure'] += 1
                else:
                    target = 'common' if all(x['cwr'][dim] in ('YES', 'NO') for x in (a, b)) else 'cwr_unavailable'
                    direction = (da > db) - (da < db)
                    reference = (ha > hb) - (ha < hb)
                    counts[target]['tie' if direction == 0 else 'agreement' if direction == reference else 'opposition'] += 1
    out = {}
    for name, c in counts.items():
        n = sum(c.values())
        out[name] = {'agreement': c['agreement'], 'opposition': c['opposition'], 'tie': c['tie'], 'n': n,
                     'mean_credit': (c['agreement'] + c['tie'] / 2) / n if n else None}
    if sum(exclusions.values()) + sum(x['n'] for x in out.values()) != 90:
        raise ValueError('planned slots do not reconcile')
    published = analysis['dimensions'][dim]['pooled']['direct']
    for k in ('agreement', 'opposition', 'tie'):
        if out['common'][k] != published.get(k, 0):
            raise ValueError('existing common comparison differs')
    result[dim] = {'planned_slots': 90, 'exclusions': dict(exclusions), 'direct': out}

print(json.dumps({'policy': 'posthoc_direct_availability_v1', 'freeze_sha256': FREEZE,
                  'source_sha256': r.SOURCE_SHA, 'dimensions': result,
                  'limitations': ['Selected, exposed development sample; dependent passage/coder slots.',
                                  'CWR and human dimensions are different constructs; direct and CWR differ in scale.',
                                  'Additional direct-only slots do not support a matched comparison or causal inference.']},
                 sort_keys=True, indent=2, allow_nan=False))
