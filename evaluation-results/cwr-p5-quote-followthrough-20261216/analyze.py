"""Measure exact quote persistence in saved paired revision-development data."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

PINS = {
    'originals-development.json': 'ce93d077f0543466f2bf602b3b2801496590a70fbc1fd2c8a61b621d157bf2a2',
    'feedback-development.json': '6bfa5d37bb749760fcf55fc7bc8815d251ff3c76ce99e549ce5c55f693c3e412',
    'revisions-development.json': '3785df7cd277d4a36b91af24f956e9bde9bc2c229c89d4dffc68f9142c48b162',
    'revisions-summary.json': 'c5d7289c9b6c81e9552452f9960826f2839c94caef5432c9c57099a0f2685687',
}


def digest(text):
    return sha256(text.encode('utf-8')).hexdigest()


def load(root, name):
    raw = (root / name).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('Unexpected input: ' + name)
    return json.loads(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    args = p.parse_args()
    originals = load(args.source, 'originals-development.json')['drafts']
    feedback = load(args.source, 'feedback-development.json')['feedbacks']
    revisions = load(args.source, 'revisions-development.json')['revisions']
    summary = load(args.source, 'revisions-summary.json')
    roots = {r['root_id']: r for r in originals}
    feeds = {(r['root_id'], r['method']): r for r in feedback}
    revs = {(r['root_id'], r['method']): r for r in revisions}
    methods = ('generic', 'cwr')
    if len(roots) != 12 or set(feeds) != {(r, m) for r in roots for m in methods} or set(revs) != set(feeds):
        raise ValueError('Unexpected matched membership')
    clean = set(summary['execution_exception']['pre_evaluation_analysis_disclosure']['clean_execution_comparison_root_ids'])
    if len(clean) != 8 or not clean <= set(roots):
        raise ValueError('Unexpected clean subset')
    groups = {'all_development': set(roots), 'clean_execution': clean}
    output = {}
    for group, selected in groups.items():
        result = {}
        shared_exact = sum(len({i['quote'] for i in feeds[root_id, 'cwr']['issues']} &
                               {i['quote'] for i in feeds[root_id, 'generic']['issues']})
                           for root_id in selected)
        for quoted_by in methods:
            totals = Counter()
            comparisons = Counter()
            for root_id in sorted(selected):
                original = roots[root_id]
                f = feeds[root_id, quoted_by]
                if f['form'] != original['form']:
                    raise ValueError('Feedback form mismatch')
                quotes = [x['quote'] for x in f['issues']]
                if not quotes or any(not isinstance(q, str) or not q or q not in original['text'] or q not in f['feedback_body'] for q in quotes):
                    raise ValueError('Feedback quote is not grounded')
                totals['duplicate_issue_quotes'] += len(quotes) - len(set(quotes))
                quotes = list(dict.fromkeys(quotes))
                totals['unique_issue_quotes'] += len(quotes)
                totals['quotes_repeated_in_original'] += sum(original['text'].count(q) > 1 for q in quotes)
                other = 'generic' if quoted_by == 'cwr' else 'cwr'
                other_quotes = {i['quote'] for i in feeds[root_id, other]['issues']}
                exclusive = [q for q in quotes if q not in other_quotes]
                totals['exclusive_quotes'] += len(exclusive)
                totals['roots_with_exclusive_quotes'] += bool(exclusive)
                for m in methods:
                    rev = revs[root_id, m]
                    if (rev['form'] != original['form'] or rev['original_text_sha256'] != digest(original['text'])
                            or rev['revision_text_sha256'] != digest(rev['text'])
                            or rev['feedback_body_sha256'] != digest(feeds[root_id, m]['feedback_body'])):
                        raise ValueError('Revision binding mismatch')
                removed = {m: sum(q not in revs[root_id, m]['text'] for q in quotes) for m in methods}
                for m in methods:
                    totals[m + '_quotes_absent'] += removed[m]
                    totals[m + '_roots_any_absent'] += removed[m] > 0
                    totals[m + '_exclusive_quotes_absent'] += sum(q not in revs[root_id, m]['text'] for q in exclusive)
                delta = Fraction(removed[quoted_by], len(quotes)) - Fraction(removed['generic' if quoted_by == 'cwr' else 'cwr'], len(quotes))
                comparisons['matched_arm_more' if delta > 0 else 'other_arm_more' if delta < 0 else 'equal'] += 1
            result[quoted_by + '_feedback_quotes'] = dict(totals)
            result[quoted_by + '_feedback_root_comparison'] = {k: comparisons[k] for k in ('matched_arm_more', 'other_arm_more', 'equal')}
        output[group] = {'roots': len(selected), 'shared_exact_quotes': shared_exact, 'results': result}
    record = {'policy': 'p5_revision_exact_quote_persistence_v1', 'inputs_sha256': PINS,
              'cohorts': output,
              'limitations': ['Post-hoc selected synthetic development roots, not human validation or a controlled causal estimate.',
                  'Exact substring absence can reflect wording, punctuation, deletion, relocation or transcription; it does not establish that an issue was fixed or quality improved.',
                  'Feedback arms identify potentially different or overlapping passages. Quotes within a root are dependent; root comparisons use each root equally.',
                  'The four excerpt roots have the documented generic-arm execution exception; clean subset excludes all four.',
                  'Revisions were produced by the same provider/model family as feedback; no new evaluation or model contact.']}
    payload = json.dumps(record, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    sys.stdout.buffer.write(payload.encode('utf-8'))


if __name__ == '__main__':
    main()
