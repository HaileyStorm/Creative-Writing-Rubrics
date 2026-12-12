"""Reproduce the aggregate control review from the separately retained inputs."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

PINS = {
    'packet': 'ba2813eaf5b6ad5c477f1e47b7dae6923c89dbd8fcbd071054603aae275bdbcb',
    'mapping': 'a4ec84153dbec381c3f47d439197c3d5ce2d3a67dca310a4a295b7dd2b4713dd',
    'review': '744583141d62f871969983e5481a5111584dcb5927faf4e68fdb7fa47cd24e8d',
    'fiction_index': '5668b494a0bd0d7b5b89d0273ba54bf134430181740401c6cf39d557082a4d62',
    'poetry_gate': 'a0c5a7b2084a74d3672468abe48ace249bf8452facd26498c36204bc128f2c61',
}
STATES = {'YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS'}


def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Input hash mismatch: ' + path.name)
    return json.loads(raw)


def rows(report):
    return ([q for section in ('domains', 'penalties') for group in report[section] for q in group['questions']]
            + [q for section in ('hard_gates', 'supplemental') for q in report[section]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('packet', 'mapping', 'review', 'fiction-index', 'poetry-gate', 'fiction-root', 'poetry-root'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    packet = load(args.packet, PINS['packet'])
    mapping = load(args.mapping, PINS['mapping'])['cases']
    review = load(args.review, PINS['review'])
    fiction = {r['case']: r for r in load(args.fiction_index, PINS['fiction_index'])['cases']}
    poetry = load(args.poetry_gate, PINS['poetry_gate'])['files']
    cases = {r['case']: r for r in packet['cases']}
    if len(cases) != 12 or len(review) != 12 or {r['case'] for r in review} != set(cases):
        raise ValueError('Review membership differs')
    comparisons, review_states, saved_states, fragments, forms = Counter(), Counter(), Counter(), Counter(), Counter()
    for item in review:
        if set(item) != {'case', 'verdict', 'reason', 'evidence'} or item['verdict'] not in STATES:
            raise ValueError('Invalid review decision')
        meta = mapping[item['case']]
        if meta['cohort'] == 'poetry':
            relative = f"{meta['case']}/cwr/score.json"
            score = load(args.poetry_root / relative, poetry[relative]['sha256'])
        elif meta['cohort'] == 'fiction':
            n = meta['case']
            score = load(args.fiction_root / f'case-{n:03d}/cwr-run/score.json', fiction[n]['score_sha256'])
        else:
            raise ValueError('Unknown cohort')
        saved = [r['verdict'] for r in rows(score) if r['question_id'] == meta['question_id']]
        if len(saved) != 1 or saved[0] not in STATES:
            raise ValueError('Saved state missing or ambiguous')
        forms[meta['cohort']] += 1
        comparisons['match' if item['verdict'] == saved[0] else 'different'] += 1
        review_states[item['verdict']] += 1
        saved_states[saved[0]] += 1
        sources = [cases[item['case']]['artifact'], *cases[item['case']]['contexts']]
        source_words = [' '.join(s.split()) for s in sources]
        excerpts = re.findall(r'"([^"]+)"', item['evidence'])
        if not excerpts:
            fragments['no_quoted_fragment'] += 1
        elif all(any(' '.join(q.replace('\\n', '\n').split()) in s for s in source_words) for q in excerpts):
            fragments['all_found_with_whitespace_normalization'] += 1
        else:
            fragments['not_all_found'] += 1
    if forms != {'fiction': 6, 'poetry': 6}:
        raise ValueError('Cohort composition differs')
    out = {'policy': 'cwr_cross_form_source_first_control_v1', 'cases': 12,
           'cases_by_form': dict(sorted(forms.items())), 'comparison_counts': dict(sorted(comparisons.items())),
           'review_states': dict(sorted(review_states.items())), 'saved_states': dict(sorted(saved_states.items())),
           'quote_fragment_check': dict(sorted(fragments.items())), 'source_sha256': PINS,
           'reviewer_model_requested': 'gpt-6.1-sol', 'reviewer_effort_requested': 'high',
           'limitations': ['One fallible agent; form was visible and selected cases are not representative human judgments.',
                           'The reviewer received the source and criterion, not the saved verdict; selection followed prior cohort-level analysis.',
                           'The seven previously selected extreme criteria and four previously reviewed cases were excluded.',
                           'Agreement does not establish correctness, and a quote match does not establish relevance.',
                           'Review was transcribed locally, not bound to an independently signed transcript.',
                           'No independent human validation, causal explanation or candidate promotion follows.']}
    sys.stdout.buffer.write((json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
