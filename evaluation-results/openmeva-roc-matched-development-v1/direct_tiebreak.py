"""Post-hoc direct-first tie-break on the existing OpenMEVA development cohort."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

FREEZE = 'a48b193c5c9d83e8700c515f300c99ad9254d6115f2775c6b901010afe8235d4'
REF = '1429c8a56bc640167e6ba91d2b2f60fc004c05ae500d0aab154a32bf963c4242'


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Input hash differs: ' + path.name)
    return json.loads(raw)


def sign(value):
    return (value > 0) - (value < 0)


def analyze(root):
    freeze = read(root / 'development-predictions-freeze-v1.json', FREEZE)
    reference = read(root / 'selected-scores-v1.private.json', REF)
    if reference['prediction_freeze_sha256'] != FREEZE:
        raise ValueError('Prediction/reference binding differs')
    refs = {(row['group_key_sha256'], row['model_label']): row for row in reference['records']}
    if len(refs) != 25 or len(reference['records']) != 25 or len(freeze['cases']) != 25:
        raise ValueError('Membership differs')
    groups = defaultdict(list)
    seen = set()
    for row in freeze['cases']:
        key = (row['group_key_sha256'], row['model_label'])
        if key in seen:
            raise ValueError('Duplicate case')
        seen.add(key)
        ref = refs[key]
        if ref['state'] != 'valid' or len(ref['scores']) != 5:
            raise ValueError('Reference unavailable')
        target = sum(Fraction(str(x)) for x in ref['scores']) / 5
        groups[key[0]].append((row, target))
    if len(groups) != 5 or any(len(rows) != 5 for rows in groups.values()):
        raise ValueError('Group membership differs')
    methods = ('cwr', 'direct', 'words', 'direct_then_cwr', 'direct_then_longer')
    totals = {m: Counter() for m in methods}
    group_credits = {m: [] for m in methods}
    reference_ties = missing = 0
    for members in groups.values():
        counts = {m: Counter() for m in methods}
        for (a, ha), (b, hb) in combinations(members, 2):
            if ha == hb:
                reference_ties += 1
                continue
            if any(a.get(k) is None or b.get(k) is None for k in ('direct', 'cwr', 'words')):
                missing += 1
                continue
            d = sign(Fraction(str(a['direct'])) - Fraction(str(b['direct'])))
            c = sign(Fraction(str(a['cwr'])) - Fraction(str(b['cwr'])))
            w = sign(a['words'] - b['words'])
            predictions = {'cwr': c, 'direct': d, 'words': w,
                           'direct_then_cwr': d or c, 'direct_then_longer': d or w}
            for m, prediction in predictions.items():
                category = 'tie' if not prediction else 'match' if prediction == sign(ha - hb) else 'opposition'
                counts[m][category] += 1
        for m in methods:
            n = sum(counts[m].values())
            if not n:
                raise ValueError('No eligible pairs for a group')
            totals[m].update(counts[m])
            group_credits[m].append(Fraction(2 * counts[m]['match'] + counts[m]['tie'], 2 * n))
    if (reference_ties, missing) != (4, 8) or totals['cwr'] != Counter(match=32, opposition=6):
        raise ValueError('Published comparison differs')
    return {'planned_pairs': 50, 'reference_ties': reference_ties, 'missing_prediction_pairs': missing,
            'methods': {m: {'matches': totals[m]['match'], 'ties': totals[m]['tie'],
                            'oppositions': totals[m]['opposition'],
                            'equal_opening_credit': float(sum(group_credits[m]) / 5)} for m in methods},
            'limitation': 'Post-hoc comparison on the same exposed development data and saved judgments; not independent validation.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--study-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = analyze(args.study_root)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
