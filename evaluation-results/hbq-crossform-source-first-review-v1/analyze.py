"""Compare one source-first review with saved score states, without exporting text."""
from collections import Counter
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

PINS = {
    'packet': 'fe9af522e60e33c09ca64c128f6022c816dba2b8178fd734a675a99dce2de612',
    'mapping': 'f2ea5bc6965eed9f852825c7f00c3f2904fa0417212b4b526e882bde8202ba6b',
    'review': 'a4766aeca099b5085a15a9b334a56730b326664d2fd51a992b332674dfe1e2ff',
    'fiction_index': '5668b494a0bd0d7b5b89d0273ba54bf134430181740401c6cf39d557082a4d62',
    'poetry_gate': 'a0c5a7b2084a74d3672468abe48ace249bf8452facd26498c36204bc128f2c61',
}


def load(path, expected=None):
    raw = path.read_bytes()
    if expected is not None and sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return raw


def score_rows(report):
    rows = [q for section in ('domains', 'penalties') for group in report[section] for q in group['questions']]
    return rows + [q for section in ('hard_gates', 'supplemental') for q in report[section]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('packet', 'mapping', 'review', 'fiction-index', 'poetry-gate', 'fiction-root', 'poetry-root'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    packet = json.loads(load(args.packet, PINS['packet']))
    mapping = json.loads(load(args.mapping, PINS['mapping']))
    index = json.loads(load(args.fiction_index, PINS['fiction_index']))
    gate = json.loads(load(args.poetry_gate, PINS['poetry_gate']))
    review_raw = load(args.review, PINS['review'])
    pattern = re.compile(r'^\| ([A-D]) \| (Q[1-7]) \| (SUPPORTED|CONTRADICTED|UNCERTAIN) \| (.*?) \|$', re.M)
    parsed = pattern.findall(review_raw.decode('utf-8'))
    if len(parsed) != 28 or len({(c, q) for c, q, _, _ in parsed}) != 28:
        raise ValueError('Review does not cover each case/question once')
    stories = {row['case']: [row['artifact'], *row['contexts']] for row in packet['cases']}
    index_by_case = {row['case']: row for row in index['cases']}
    results, quote_counts, unmatched = [], Counter(), []
    for case, question, judgment, reason in parsed:
        meta = mapping['cases'][case]
        if meta['cohort'] == 'poetry':
            relative = f"{meta['case']}/cwr/score.json"
            report = json.loads(load(args.poetry_root / relative, gate['files'][relative]['sha256']))
        elif meta['cohort'] == 'fiction':
            case_number = meta['case']
            report = json.loads(load(args.fiction_root / f'case-{case_number:03d}/cwr-run/score.json', index_by_case[case_number]['score_sha256']))
        else:
            raise ValueError('Unknown cohort')
        qid = mapping['criteria'][question]
        matches = [row for row in score_rows(report) if row['question_id'] == qid]
        if len(matches) != 1 or matches[0]['verdict'] not in ('YES', 'NO'):
            raise ValueError('Saved effective score state differs')
        saved = matches[0]['verdict']
        comparison = ('uncertain' if judgment == 'UNCERTAIN' else
                      'agree' if (judgment, saved) in {('SUPPORTED', 'YES'), ('CONTRADICTED', 'NO')} else 'disagree')
        quotes = re.findall(r'“([^”]+)”', reason)
        for quote in quotes:
            if any(quote in source for source in stories[case]):
                quote_counts['literal'] += 1
            elif ' / ' in quote and any(' '.join(quote.replace(' / ', ' ').split()) in ' '.join(source.split()) for source in stories[case]):
                quote_counts['slash_and_whitespace_normalized'] += 1
            elif quote.rstrip('.,;:!?') and any(quote.rstrip('.,;:!?') in source for source in stories[case]):
                quote_counts['terminal_punctuation_removed'] += 1
            else:
                quote_counts['unmatched'] += 1
                unmatched.append({'case': case, 'question': question})
        results.append({'case': case, 'cohort': meta['cohort'], 'question': question,
                        'question_id': qid, 'review': judgment, 'saved_state': saved,
                        'comparison': comparison, 'quoted_spans': len(quotes)})
    counts = Counter(row['comparison'] for row in results)
    intended = [row for row in results if row['question_id'] == 'core.emotional_and_intellectual_effect.intended_effect']
    out = {'policy': 'cwr_cross_form_source_first_agent_review_public_v1',
           'scope': {'cases': 4, 'poetry_cases': 2, 'fiction_cases': 2, 'criteria': 7, 'review_decisions': 28},
           'reviewer_model_requested': 'gpt-6.1-sol', 'reviewer_effort_requested': 'high',
           'comparison_counts': dict(sorted(counts.items())),
           'intended_effect_review': dict(sorted(Counter(r['review'] for r in intended).items())),
           'review_quote_presence': dict(sorted(quote_counts.items())),
           'source_sha256': PINS,
           'limitations': ['One fallible agent; four post-result selected cases, not independent human ratings or a representative sample.',
                           'Cases reveal their form. The reviewer was instructed to use the packet only and received no saved verdicts or human ratings.',
                           'A literal quotation match is not proof of relevance; normalized whitespace or removed punctuation is not literal byte-for-byte quotation.',
                           'Reviewer uncertainty about intent is an interpretation, not evidence the original judgment is wrong.',
                           'The reviewer was instructed not to infer unstated author intention; the saved judge could apply a different interpretation.',
                           'The response was transcribed locally from the agent result; hashes bind that transcription, not an independent signed transcript.',
                           'No causal explanation, human validation, provider attestation or candidate promotion follows.']}
    raw = (json.dumps(out, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    sys.stdout.buffer.write(raw)


if __name__ == '__main__':
    main()
