"""Reproduce aggregate assessed-criterion and pair-order sensitivity.

Pass the private visualization directory as the sole argument. The analysis
reads score reports and predictions only, never human reference labels or prose.
It writes aggregate JSON to stdout and verifies every retained score hash.
"""
import hashlib
import itertools
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path


PANELS = {
    'cohesentia_reserve': ('cohesentia-reserve-20261215', 'live-cohesentia-v1', '4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6'),
    'cohesentia_followup': ('cohesentia-direct-tiebreak-20261215', 'live-v1', '68f97e64e4d0885867ef27f8208e3955067a3dcef6f2ce5fd841dd7e039eea3c'),
    'plotguided': ('plotguided-confirmation-20261215', 'live-plotguided-v1', '9ef1bf259c831ca399a4ac474e32d58fa6b1192898f635ee120a85bfc106e173'),
    'nextchapter': ('nextchapter-coherence-20261214', 'live-nextchapter-coherence-v1', 'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da'),
}
PREFIX = 'core.coherence_and_comprehensibility.'
IDS = {PREFIX + s for s in ('sentence_meaning', 'referents', 'local_sequence',
       'global_sequence', 'transitions', 'intentional_difficulty', 'no_drift')}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def project(rows, ids):
    weight = sum((Fraction(str(rows[i]['weight'])) for i in ids), Fraction())
    if weight == 0:
        raise ValueError('empty or zero-weight shared comparison')
    def contribution(i):
        row = rows[i]
        confidence = Fraction(str(row['confidence']))
        return Fraction(str(row['weight'])) * (confidence if row['verdict'] == 'YES' else 1 - confidence)
    return sum((contribution(i) for i in ids), Fraction()) / weight


def pair_stats(rows, same_context=False):
    result = Counter()
    for a, b in itertools.combinations(rows, 2):
        if same_context and a['context'] != b['context']:
            continue
        result['pairs'] += 1
        if a['mask'] == b['mask']:
            result['same_mask'] += 1
        else:
            result['different_mask'] += 1
        shared = a['mask'] & b['mask']
        if any(a['weights'][i] != b['weights'][i] for i in shared):
            raise ValueError('shared weights differ')
        old = (a['value'] > b['value']) - (a['value'] < b['value'])
        pa, pb = project(a['questions'], shared), project(b['questions'], shared)
        new = (pa > pb) - (pa < pb)
        if old * new == -1:
            result['strict_reversal'] += 1
        elif old and not new:
            result['strict_to_tie'] += 1
        elif not old and new:
            result['tie_to_strict'] += 1
        else:
            result['unchanged'] += 1
        if a['mask'] == b['mask'] and old != new:
            raise ValueError('same-mask ordering changed')
    return {k: result[k] for k in ('pairs', 'same_mask', 'different_mask', 'strict_reversal',
                                    'strict_to_tie', 'tie_to_strict', 'unchanged')}


def main(base):
    result = {'panels': {}, 'counts': {}, 'limitations': [
        'Each pair uses its own assessed intersection; pairwise orderings need not form a coherent panel-wide ranking.',
        'These are retained model scores, not evidence that either ordering agrees with readers or experts.',
    ]}
    totals = Counter()
    for name, (folder, scores, manifest_hash) in PANELS.items():
        root = base / folder
        raw = (root / 'predictions-v1.private.json').read_bytes()
        if sha(raw) != manifest_hash:
            raise ValueError('private manifest digest mismatch: ' + name)
        manifest = json.loads(raw)
        source_rows = manifest.get('rows', manifest.get('cases'))
        retained, masks, omitted = [], Counter(), Counter()
        for item in source_rows:
            record = item.get('cwr', item)
            path = root / scores / ('case-%03d' % item['ordinal']) / 'cwr' / 'score.json'
            score_raw = path.read_bytes()
            if sha(score_raw) != record['score_sha256']:
                raise ValueError('score digest mismatch: ' + name)
            totals['score_hashes_verified'] += 1
            score = json.loads(score_raw)
            found = [q for domain in score['domains'] for q in domain['questions'] if q['question_id'] in IDS]
            if len(found) != 7 or {q['question_id'] for q in found} != IDS:
                raise ValueError('invalid seven-question score')
            questions = {q['question_id']: q for q in found}
            mask = {i for i in IDS if questions[i]['verdict'] in ('YES', 'NO')}
            value = record['confidence_projection']
            if value is None:
                totals['excluded_missing_projection'] += 1
                continue
            for i in IDS - mask:
                state = questions[i]['verdict']
                if state not in ('NOT_APPLICABLE', 'CANNOT_ASSESS'):
                    raise ValueError('unexpected verdict')
                omitted[i.removeprefix(PREFIX) + ':' + state] += 1
            exact = Fraction(value)
            if project(questions, mask) != exact:
                raise ValueError('frozen projection mismatch: ' + name)
            totals['frozen_projections_reproduced'] += 1
            masks[str(len(mask))] += 1
            retained.append({'mask': mask, 'questions': questions, 'value': exact,
                             'weights': {i: Fraction(str(questions[i]['weight'])) for i in mask},
                             'context': (item.get('population'), item.get('context_ordinal'))})
        panel = {'score_files': len(source_rows), 'included': len(retained),
                 'assessed_counts': dict(sorted(masks.items())),
                 'unassessed_states_by_question': dict(sorted(omitted.items())),
                 'all_pairs': pair_stats(retained)}
        if name == 'nextchapter':
            panel['same_population_and_context_pairs'] = pair_stats(retained, same_context=True)
        result['panels'][name] = panel
    result['counts'] = dict(sorted(totals.items()))
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python analyze.py PRIVATE_VISUALIZATION_ROOT')
    print(json.dumps(main(Path(sys.argv[1])), indent=2, sort_keys=True))
