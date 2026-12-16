"""Compare already-saved CWR predictions with source-published text features."""
import collections
import argparse
import csv
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import random

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git_blob(path):
    b = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()

def jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines()]

def truncate(text):
    # Source transcript_preprocessing.ipynb, excluding its irrelevant no-punctuation branch.
    index = max(text.rfind(c) for c in '.!?"')
    return text if index == -1 else text[:index + 1]

def sign(x):
    return (x > 0) - (x < 0)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--transcripts', type=Path, required=True,
                        help='source transcript CSV or a locally projected text-only JSONL')
    parser.add_argument('--features', type=Path, required=True,
                        help='source TextDescriptives CSV or a locally projected feature-only JSONL')
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--predictions', type=Path, required=True)
    parser.add_argument('--references', type=Path, required=True)
    parser.add_argument('--projected', action='store_true', help='use retained locally projected JSONL')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    story_path, feat_path = args.transcripts, args.features
    inp_path, pred_path, ref_path = args.inputs, args.predictions, args.references
    expected = {inp_path:'1183825b062958109575e0ee8a13115f41bd7bea6f719fdac9565add747f6769',
                pred_path:'4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6',
                ref_path:'81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652'}
    if any(sha(p) != digest for p, digest in expected.items()):
        raise ValueError('saved CWR input digest mismatch')
    if args.projected:
        if sha(story_path) != 'b0f627fcdff4772ef69e64eb3964f2eca4ea92dc2411854db11f2d883d6e5f02' or sha(feat_path) != '856ea88f802ab12eb00fdebf50418612ec181fa89e5cf20d9ed30d967c065234':
            raise ValueError('projected source digest mismatch')
        stories, feature_rows = jsonl(story_path), jsonl(feat_path)
    else:
        if git_blob(story_path) != 'b8f493ec93c8c8d3f4a7fd6893c78f5e7b711896' or git_blob(feat_path) != '0d2ce0a74f26eaa57599e3d872655b0662141a01':
            raise ValueError('external source Git blob mismatch')
        with story_path.open(encoding='utf-8', newline='') as f:
            stories = [{'index': r[''], 'text': r['Text']} for r in csv.DictReader(f)]
        with feat_path.open(encoding='utf-8', newline='') as f:
            feature_rows = [{'index': r[''], 'first': float(r['first_order_coherence']) if r['first_order_coherence'] else None,
                'second': float(r['second_order_coherence']) if r['second_order_coherence'] else None} for r in csv.DictReader(f)]
    inp = json.loads(inp_path.read_text(encoding='utf-8'))['rows']
    pred = json.loads(pred_path.read_text(encoding='utf-8'))['rows']
    ref = json.loads(ref_path.read_text(encoding='utf-8'))['rows']
    text_index = collections.defaultdict(list)
    for row in stories:
        text_index[row['text']].append(row['index'])
    feature = {r['index']: r for r in feature_rows}
    if len(feature_rows) != len(feature):
        raise ValueError('duplicate external row index')
    rows, truncated = [], 0
    for item, prediction, reference in zip(inp, pred, ref, strict=True):
        if not (item['storyID'] == prediction['storyID'] == reference['storyID'] and item['sourceKey'] == prediction['sourceKey'] == reference['sourceKey']):
            raise ValueError('study row identity mismatch')
        original = item['text']
        transformed = truncate(original)
        matches = text_index[transformed]
        if len(matches) != 1:
            raise ValueError('external text did not match uniquely')
        truncated += transformed != original
        f = feature[matches[0]]
        if f['first'] is None or f['second'] is None:
            raise ValueError('missing external feature')
        p = prediction['cwr']
        rows.append({'first': f['first'], 'second': f['second'], 'canonical': Fraction(str(p['canonical'])),
                     'projection': Fraction(p['confidence_projection']), 'direct': prediction['direct'],
                     'words': prediction['words'],
                     'holistic': reference['holistic']['consensus'], 'incremental': reference['incremental']['consensus']})
    if len(rows) != 49:
        raise ValueError('unexpected cohort size')
    methods = ('canonical', 'projection', 'direct', 'words', 'first', 'second')
    results = {}
    for target in ('holistic', 'incremental'):
        counts = {m: collections.Counter() for m in methods}
        pairs, ref_ties = [], 0
        for i, j in itertools.combinations(range(len(rows)), 2):
            truth = sign(rows[i][target] - rows[j][target])
            if not truth:
                ref_ties += 1
                continue
            points = {}
            for m in methods:
                estimate = sign(rows[i][m] - rows[j][m])
                kind = 'tie' if not estimate else 'correct' if estimate == truth else 'wrong'
                counts[m][kind] += 1
                points[m] = 1 if kind == 'tie' else 2 if kind == 'correct' else 0
            pairs.append((i, j, points))
        n = len(pairs)
        credit = {m: (counts[m]['correct'] + counts[m]['tie']/2) / n for m in methods}
        boots = {m: [] for m in ('first', 'second')}
        rng = random.Random(20261216)
        for _ in range(3000):
            weights = collections.Counter(rng.randrange(len(rows)) for _ in rows)
            den = sum(weights[i] * weights[j] for i,j,_ in pairs)
            if den:
                for m in boots:
                    delta = sum(weights[i] * weights[j] * (p[m] - p['direct']) for i,j,p in pairs)
                    boots[m].append(delta / (2 * den))
        interval = {}
        for m, values in boots.items():
            values.sort()
            interval[m + '_minus_direct'] = {'estimate': credit[m] - credit['direct'],
                'conditional_story_bootstrap_95_percent': [values[int(.025*(len(values)-1))], values[int(.975*(len(values)-1))]],
                'usable_draws': len(values)}
        results[target] = {'n': len(rows), 'reference_ties': ref_ties, 'strict_pairs': n,
            'counts': {m: dict(counts[m]) for m in methods}, 'pair_credit': credit, 'differences': interval}
    out = {'policy': 'cohesentia_existing_textdescriptives_v1', 'source_text_blob': 'b8f493ec93c8c8d3f4a7fd6893c78f5e7b711896',
        'source_features_blob': '0d2ce0a74f26eaa57599e3d872655b0662141a01',
        'matched_unique': len(rows), 'truncated_before_features': truncated, 'results': results,
        'input_sha256': {p.name: sha(p) for p in (story_path, feat_path, inp_path, pred_path, ref_path)},
        'limitations': 'Post-hoc same publicly exposed CoheSentia cases, not independent confirmation; published features use cleaned texts and sometimes truncate them. Original source uses en_core_web_sm; feature values not independently recomputed. CWR and direct saw full texts and possibly title. Bootstrap is conditional on these stories, not a population guarantee.'}
    output = args.output
    with output.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=2, sort_keys=True, allow_nan=False)
        f.write('\n')
    print(json.dumps({'sha256': sha(output), 'result': out}, sort_keys=True))

if __name__ == '__main__':
    main()
