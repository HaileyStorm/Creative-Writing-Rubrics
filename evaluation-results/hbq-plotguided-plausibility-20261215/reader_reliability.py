"""Compare fixed predictions to held-out reader ratings in the 40-story study."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import io
from itertools import combinations
import json
from pathlib import Path
from random import Random

PINS = {'predictions-v1.private.json': '9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173',
        'references-v1.private.json': 'ef01d35f253c852268e8360b15c2606a77f45cef095c841ebfcdff0666598591',
        'prepared-v2/plan.json': '8a2b350a10019b8dc227ca5aa5694b85bfc506b846cd1210ca75c8b5f896c5b5',
        'human-source.private.csv': 'ad99523a5dd4cb57e984e7d6111db89b20265613a31b5ff7b42a966ec6a59bfc'}
METHODS = ('canonical', 'projection', 'direct', 'author', 'words', 'other_four_readers')

def read(root, name):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('source changed: '+name)
    return raw

def sign(x): return (x > 0) - (x < 0)

def half_credits(outcome): return 2 if outcome == 'correct' else 1 if outcome == 'tie' else 0

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--study-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.study_root
    pred, ref, plan = (json.loads(read(root, name)) for name in list(PINS)[:3])
    if ref['prediction_sha256'] != PINS['predictions-v1.private.json'] or pred['plan_sha256'] != PINS['prepared-v2/plan.json']:
        raise ValueError('freeze mismatch')
    lookup = {}
    for n, (p, q, z) in enumerate(zip(pred['rows'], ref['rows'], plan['cases'], strict=True), 1):
        if p['ordinal'] != n or q['ordinal'] != n or z['ordinal'] != n or p['sourceKey'] != q['sourceKey'] or q['sourceKey'] != z['sourceKey']:
            raise ValueError('case identity mismatch')
        text = (root / 'prepared-v2' / f'case-{n:03d}' / 'story.txt').read_text(encoding='utf8')
        if hashlib.sha256(text.encode()).hexdigest() != p['story_sha256'] or text in lookup:
            raise ValueError('story mismatch')
        lookup[text] = n - 1
    if len(lookup) != 40:
        raise ValueError('wrong cohort size')
    ratings = [[] for _ in lookup]
    reader = csv.DictReader(io.StringIO(read(root, 'human-source.private.csv').decode('utf8'), newline=''))
    if reader.fieldnames != ['WorkerId'] + [f'Input.text{i}' for i in range(1, 6)] + [f'Answer.text{i}' for i in range(1, 6)]:
        raise ValueError('unexpected source columns')
    for row in reader:
        for i in range(1, 6):
            text = row[f'Input.text{i}'].split('\n', 1)[0].strip()
            if text in lookup:
                v = row[f'Answer.text{i}']
                if len(v) != 1 or v not in '012345' or not row['WorkerId']:
                    raise ValueError('invalid selected rating')
                ratings[lookup[text]].append((row['WorkerId'], int(v)))
    rows = []
    for p, q, rs in zip(pred['rows'], ref['rows'], ratings, strict=True):
        if len(rs) != 5 or len({worker for worker, _ in rs}) != 5 or Fraction(sum(v for _, v in rs), 5) != Fraction(q['human_mean']) or q['author_model'] is None:
            raise ValueError('selected rating/reference mismatch')
        rows.append({'ratings': rs, 'canonical': Fraction(str(p['cwr']['canonical'])),
                     'projection': Fraction(p['cwr']['confidence_projection']), 'direct': Fraction(p['direct']),
                     'author': Fraction(str(q['author_model'])), 'words': p['words']})
    counts = {m: Counter() for m in METHODS}
    within_worker = {m: Counter() for m in METHODS}
    per_pair = []
    human_ties = 0
    same_worker_ties = same_worker_strict = 0
    for i, j in combinations(range(40), 2):
        a, b = rows[i], rows[j]
        pair_count = 0
        pair_credit = {m: 0 for m in METHODS}
        total_a = sum(v for _, v in a['ratings'])
        total_b = sum(v for _, v in b['ratings'])
        for wa, va in a['ratings']:
            for wb, vb in b['ratings']:
                h = sign(va-vb)
                if not h:
                    human_ties += 1
                    same_worker_ties += int(wa == wb)
                    continue
                pair_count += 1
                same_worker_strict += int(wa == wb)
                for m in METHODS:
                    if m == 'other_four_readers':
                        d = sign((total_a-va) - (total_b-vb))
                    else:
                        d = sign(a[m]-b[m])
                    result = 'tie' if not d else 'correct' if d == h else 'wrong'
                    counts[m][result] += 1
                    pair_credit[m] += half_credits(result)
                    if wa == wb: within_worker[m][result] += 1
        per_pair.append((i, j, pair_count, pair_credit))
    strict = sum(per_pair[n][2] for n in range(len(per_pair)))
    if strict + human_ties != 780 * 25 or any(sum(v.values()) != strict for v in counts.values()):
        raise ValueError('slot counts differ')
    rng = Random(20261215)
    contrasts = {m+'_minus_other_four_readers': (m, 'other_four_readers')
                 for m in ('canonical', 'projection', 'direct', 'author', 'words')}
    contrasts['projection_minus_direct'] = ('projection', 'direct')
    draws = {key: [] for key in contrasts}
    for _ in range(2000):
        freq = Counter(rng.randrange(40) for _ in range(40))
        den = 0
        num = {key: 0 for key in draws}
        for i, j, n, credit in per_pair:
            w = freq[i]*freq[j]
            den += w*n
            for key, (left, right) in contrasts.items(): num[key] += w*(credit[left]-credit[right])
        if den:
            for key in draws: draws[key].append(num[key]/(2*den))
    intervals = {}
    for m, values in draws.items():
        values.sort()
        intervals[m] = [values[int(.025*(len(values)-1))], values[int(.975*(len(values)-1))]] if values else None
    def describe(mapping, denominator):
        return {m: {'correct': mapping[m]['correct'], 'tie': mapping[m]['tie'], 'wrong': mapping[m]['wrong'],
                    'credit': float(Fraction(2*mapping[m]['correct']+mapping[m]['tie'], 2*denominator)) if denominator else None}
                for m in METHODS}
    out = {'policy': 'plotguided_cross_rater_heldout_slots_v1', 'source_sha256': PINS,
           'analysis_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'cases': 40, 'unordered_story_pairs': 780, 'planned_rating_pair_slots': 19500,
           'strict_rating_pair_slots': strict, 'tied_rating_pair_slots': human_ties,
           'slot_methods': describe(counts, strict),
           'same_worker_strict_slots': same_worker_strict, 'same_worker_tied_slots': same_worker_ties,
           'same_worker_methods': describe(within_worker, same_worker_strict),
           'bootstrap': {'unit': 'stories, with selected worker ratings held fixed', 'draws': 2000,
                         'difference_95_percent': intervals},
           'limitations': 'Post-hoc comparison to held-out single ratings, with repeated stories and workers. Paired ratings usually come from different people. Other-four means use each story independently and are not a human ceiling. Story bootstrap holds these workers and ratings fixed; not a representative population or judge independence claim.'}
    raw = (json.dumps(out, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as f:
        f.write(raw)
    print(json.dumps({'sha256': hashlib.sha256(raw).hexdigest(), 'strict': strict, 'ties': human_ties,
                      'same_worker_strict': same_worker_strict, 'methods': out['slot_methods'], 'bootstrap': out['bootstrap']}))

if __name__ == '__main__': main()
