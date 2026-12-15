"""Independently recount the focused ablation's paired directions."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path

PIN_P = '68f97e64e4d0885867ef27f8208e3955067a3dcef6f2ce5fd841dd7e039eea3c'
PIN_R = '3fa14cf5ae07e7d1ea068373a3dd6b739cddff7a638aeea68b7132fb96d417ae'


def load(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Changed source: ' + str(path))
    return json.loads(data)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--aggregate', required=True, type=Path)
    args = p.parse_args()
    root = args.source
    pred = load(root / 'predictions-v1.private.json', PIN_P)['cases']
    refs = load(root / 'references-v1.private.json', PIN_R)['cases']
    output = {'holistic': Counter(), 'incremental': Counter()}
    items = []
    for i, (one, ref) in enumerate(zip(pred, refs, strict=True), 1):
        if one['ordinal'] != i or ref['ordinal'] != i or one['storyID'] != ref['storyID']:
            raise ValueError('Case identity differs')
        score = load(root / f'live-v1/case-{i:03d}/cwr/score.json', one['cwr']['score_sha256'])
        numerator = denominator = Fraction()
        for q in score['domains'][0]['questions']:
            if q['question_id'].endswith('.referents') or q['verdict'] not in ('YES', 'NO'):
                continue
            weight, confidence = Fraction(str(q['weight'])), Fraction(str(q['confidence']))
            numerator += weight * (confidence if q['verdict'] == 'YES' else 1-confidence)
            denominator += weight
        items.append((Fraction(one['cwr']['confidence_projection']), numerator, denominator, ref))
    for i, a in enumerate(items):
        for b in items[i+1:]:
            for target in output:
                human = (a[3][target]['consensus'] > b[3][target]['consensus']) - (a[3][target]['consensus'] < b[3][target]['consensus'])
                if not human:
                    output[target]['human_ties'] += 1
                    continue
                for method, delta in [('full', a[0]-b[0]), ('without_referents', a[1]*b[2]-b[1]*a[2])]:
                    state = 'tie' if not delta else 'correct' if (delta > 0) == (human > 0) else 'opposite'
                    output[target][method + '_' + state] += 1
    aggregate = json.loads(args.aggregate.read_bytes())['results']
    for target, result in output.items():
        if result['human_ties'] != aggregate[target]['human_ties']:
            raise ValueError('Human ties differ')
        for method in ('full', 'without_referents'):
            for state in ('correct', 'tie', 'opposite'):
                if result[method+'_'+state] != aggregate[target]['methods'][method][state]:
                    raise ValueError('Pair recount differs')
    print(json.dumps({target: dict(counts) for target, counts in output.items()}, sort_keys=True))


if __name__ == '__main__':
    main()
