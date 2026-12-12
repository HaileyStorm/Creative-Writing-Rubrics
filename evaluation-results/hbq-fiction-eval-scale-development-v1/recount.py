"""Recount the selected fiction development results from retained private files.

Usage: python recount.py <fiction-eval-source-directory>
The private inputs are not distributed. Only aggregates are printed.
"""
import hashlib
import itertools
import json
from pathlib import Path
import sys

CASES = [
    (1, 'live-fiction-pilot-v1/case-001', '484dfd6df864ec9c0a0ea8ec717bb57cc1b0e6e5fb8d361e8243640f2c033cff', '5ccdbe91cccfd7a2388a96bfa2fe47402e6101d2fa4b424c43993d147dab4646', '4f01799e1ab8dbdafecb1fccb1529cc0abb76992d201e772eecaea0671cdfa1b'),
    (2, 'live-fiction-pilot-v1/case-002', 'f3d6310ad3a549ca5334154f318a0ee6480e918477cfe2e25e53257fcf96da69', 'fb7690f7273e9b3e956888465337ba32d061bafe7ccf6c6f176525cdc97e7727', 'cde11e60134b226dd19c15e78b42ab220c8f25780ea6e23e20851484d863564b'),
    (4, 'live-fiction-case04-v1/case-004', '2f1a70c06ea94136f28b629faece62f05d5f9e3ac4d2ad6832a5d5d1f2daff95', '291175f16d3b3a174adeb45f376d21f384aa52bed6258a5046b2512e7bc75ab7', '48aa22f72479ad61caf9eacf6130fd522177969edf95bf5b99efa6cbf26e3506'),
]
SCHEMA = '3d9177557efac0ce127f6ced15aab6175bf5e114dec60fee7e8bc13a0e6edaa3'
PREFIX = '0d6d75aaf257c2b44b7bdc56294e2f2b39d63d06122bfceeee62bb11f42b7435'
FOURTH = 'f74f00e90b1bb53f9afc226abc951b6ee38e239ad9168d04f20b312a5486cdcd'

def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Saved input changed: ' + path.name)
    return json.loads(raw)

def main(root):
    prefix = read(root / 'fiction-predictions-terminal-prefix-v1.json', PREFIX)
    fourth = read(root / 'fiction-case04-candidate-v1.json', FOURTH)
    candidates = {row['case']: row for row in prefix['records']}
    candidates[4] = fourth
    cwr, direct, coverage, widths = [], [], [], []
    for number, directory, score_hash, complete_hash, message_hash in CASES:
        case = root / directory
        if read(case / 'completed.json', complete_hash) != {'case': number, 'reference_ratings_read': False}:
            raise ValueError('Completion differs')
        score = read(case / 'cwr/score.json', score_hash)
        if score['status'] != 'SCORED':
            raise ValueError('Case not scored')
        schema = read(case / 'comparator/schema.json', SCHEMA)
        if schema['properties']['overall_quality'] != {'type': 'integer', 'minimum': 1, 'maximum': 5}:
            raise ValueError('Comparator scale differs')
        direct_score = read(case / 'comparator/responses/batch-0001.attempt-0001.message.json', message_hash)['overall_quality']
        if type(direct_score) is not int or not 1 <= direct_score <= 5:
            raise ValueError('Comparator value invalid')
        projection = candidates[number]
        if projection['baseline_score'] != score['final_score'] or projection['candidate_score'] != score['final_score'] or projection['projection_changes'] != 0:
            raise ValueError('Candidate projection differs')
        cwr.append(score['final_score']['observed'])
        coverage.append(score['coverage'])
        widths.append(score['final_score']['upper'] - score['final_score']['lower'])
        direct.append(direct_score)
    ties = lambda xs: sum(xs[i] == xs[j] for i, j in itertools.combinations(range(len(xs)), 2))
    result = {'policy': 'fiction_eval_selected_scale_summary_v1', 'planned_cases': 12, 'completed_cases': 3,
              'cwr': {'scale': [0, 100], 'range': [min(cwr), max(cwr)], 'distinct': len(set(cwr)),
                      'tied_pairs': ties(cwr), 'coverage_range': [min(coverage), max(coverage)],
                      'score_bound_width_range': [round(min(widths), 4), round(max(widths), 4)]},
              'direct_overall': {'scale': [1, 5], 'range': [min(direct), max(direct)],
                                 'distinct': len(set(direct)), 'tied_pairs': ties(direct)},
              'candidate_projection_changed_cases': 0, 'pair_count': 3,
              'limitations': 'Selected incomplete development subset; differing prompts and scale granularity. No human reference or provider attestation follows. Score bounds are not confidence intervals.'}
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
