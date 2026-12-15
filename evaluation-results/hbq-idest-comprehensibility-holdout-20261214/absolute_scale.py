"""Post-hoc absolute-scale sensitivity on the retained IDEST holdout."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random

PREDICTIONS = 'ccfdf613686ee33362f3212be55dae6318aa4b892b927ee24937326ab6158510'
REFERENCES = 'bc32c14fbd71ee5f9ebb3eb80633a3a585d5ad6496ce860516f13cf13f84af8d'
METHODS = ('canonical', 'projection', 'direct', 'midpoint')
SEED, DRAWS = 20261215, 5000


def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('input hash differs: ' + path.name)
    return json.loads(raw)


def run(root):
    frozen = read(root / 'predictions-holdout-combined-v1.private.json', PREDICTIONS)
    refs = read(root / 'selected-reference-holdout-combined-v1.private.json', REFERENCES)
    if refs['freeze_sha256'] != PREDICTIONS or len(frozen['cases']) != 72 or len(refs['cases']) != 70:
        raise ValueError('freeze/reference inventory differs')
    predictions = {r['ordinal']: r for r in frozen['cases']}
    if len(predictions) != 72:
        raise ValueError('duplicate prediction ordinal')
    groups = defaultdict(list)
    seen = set()
    for ref in refs['cases']:
        ordinal = ref['ordinal']
        if ordinal in seen:
            raise ValueError('duplicate reference ordinal')
        seen.add(ordinal)
        pred = predictions[ordinal]
        if pred['state'] != 'completed' or pred['story_sha256'] != ref['story_sha256']:
            raise ValueError('prediction/reference binding differs')
        target = (Fraction(str(ref['reader_mean'])) - 1) / 8
        values = {'canonical': Fraction(str(pred['canonical'])) / 100,
                  'projection': Fraction(pred['confidence_projection']),
                  'direct': (Fraction(pred['direct']) - 1) / 8,
                  'midpoint': Fraction(1, 2)}
        if not 0 <= target <= 1 or any(not 0 <= value <= 1 for value in values.values()):
            raise ValueError('value outside mapped scale')
        groups[ref['language']].append((target, values))
    if len(groups) != 6 or sum(map(len, groups.values())) != 70:
        raise ValueError('language inventory differs')
    per_language = {}
    case_comparison = Counter()
    for lang, rows in sorted(groups.items()):
        per_language[lang] = {'cases': len(rows), 'methods': {}}
        for method in METHODS:
            differences = [values[method] - target for target, values in rows]
            per_language[lang]['methods'][method] = {
                'mae': float(sum(map(abs, differences)) / len(rows)),
                'mean_difference': float(sum(differences) / len(rows)),
                'above': sum(x > 0 for x in differences),
                'below': sum(x < 0 for x in differences),
                'equal': sum(x == 0 for x in differences),
            }
        for target, values in rows:
            a, b = abs(values['projection'] - target), abs(values['direct'] - target)
            case_comparison['projection_closer' if a < b else 'direct_closer' if b < a else 'equal'] += 1
    def group_mean(rows, method):
        return sum(abs(v[method] - target) for target, v in rows) / len(rows)
    means = {m: sum(group_mean(rows, m) for rows in groups.values()) / 6 for m in METHODS}
    rng = random.Random(SEED)
    deltas = {'projection_minus_direct': [], 'projection_minus_canonical': []}
    for _ in range(DRAWS):
        samples = [[rows[rng.randrange(len(rows))] for _ in rows]
                   for _, rows in sorted(groups.items())]
        draw = {m: sum(group_mean(rows, m) for rows in samples) / 6 for m in METHODS}
        deltas['projection_minus_direct'].append(draw['projection'] - draw['direct'])
        deltas['projection_minus_canonical'].append(draw['projection'] - draw['canonical'])
    def interval(values):
        values.sort()
        return [float(values[(len(values)-1)*n//1000]) for n in (25, 975)]
    return {'cases': 70, 'planned_cases': 72, 'excluded_held_cases': 2,
            'equal_language_mean_absolute_error': {m: float(means[m]) for m in METHODS},
            'case_comparison_projection_vs_direct': dict(case_comparison),
            'paired_bootstrap': {'seed': SEED, 'draws': DRAWS,
                                 'intervals': {k: interval(v) for k, v in deltas.items()}},
            'per_language': per_language,
            'limitations': ['Post-hoc affine scale comparison; interval spacing and equal endpoints are assumptions.',
                            'Not a calibration test of probability or an independent-source validation.',
                            'Bootstrap resamples stories within language, not readers, sources or selection.',
                            'Two held cases remain missing and shared readers may induce dependence.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = run(args.study_root)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
