"""Aggregate explanation/evidence metadata for seven saved criterion contrasts.

The report never emits note or evidence text, individual decisions or source
stories. It is a retrospective metadata check, not semantic validation.
"""
from collections import Counter, defaultdict
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

POETRY_PIN = '685836e74091ec0e618dd0af9154718b3a26b59d068f89561d53e0ae827af94a'
INDEX_PIN = '5668b494a0bd0d7b5b89d0273ba54bf134430181740401c6cf39d557082a4d62'
FINDING_PIN = '7845c21f30220b480ae11c751575d959ddef95a535ae2d89c97b373d685adaac'
PLACEHOLDERS = {'placeholder', 'pending', 'placeholder while criteria are loaded'}


def load(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Changed source: ' + path.name)
    return raw


def summarize(rows):
    notes = [r.get('note') for r in rows]
    if not all(isinstance(note, str) for note in notes):
        raise ValueError('Unsupported note')
    records_with_quote = records_with_summary = records_with_reference = neither = 0
    for row in rows:
        evidence = row.get('evidence')
        if not isinstance(evidence, list) or not all(isinstance(e, dict) for e in evidence):
            raise ValueError('Unsupported evidence')
        has_quote = any(isinstance(e.get('exact_quote'), str) and e['exact_quote'].strip() for e in evidence)
        has_summary = any(isinstance(e.get('summary'), str) and e['summary'].strip() for e in evidence)
        records_with_quote += has_quote
        records_with_summary += has_summary
        neither += not (has_quote or has_summary)
        records_with_reference += any(isinstance(e.get('reference'), str) and e['reference'].strip() for e in evidence)
    exact = Counter(notes)
    return {'records': len(rows), 'blank_notes': sum(not x.strip() for x in notes),
            'exact_placeholder_notes': sum(' '.join(x.casefold().split()).rstrip('.') in PLACEHOLDERS for x in notes),
            'distinct_exact_notes': len(exact), 'largest_identical_note_group': max(exact.values()),
            'with_nonempty_quote_field': records_with_quote, 'with_nonempty_summary_field': records_with_summary,
            'with_neither_quote_nor_summary_field': neither,
            'with_nonempty_reference_field': records_with_reference}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('finding', 'poetry-aggregate', 'fiction-index', 'poetry-root', 'fiction-root'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    finding = json.loads(load(args.finding, FINDING_PIN))
    selected = {row['question_id'] for row in finding['criteria']}
    p = json.loads(load(args.poetry_aggregate, POETRY_PIN))
    index = json.loads(load(args.fiction_index, INDEX_PIN))
    collected = {'poetry': defaultdict(list), 'fiction': defaultdict(list)}
    poetry_files = [item for item in p['sources']['model_record_files'].items() if item[0].endswith('/verdicts.jsonl')]
    if len(poetry_files) != 11:
        raise ValueError('Unexpected poetry population')
    for relative, pin in sorted(poetry_files):
        raw = load(args.poetry_root / relative, pin['sha256'])
        found = [json.loads(line) for line in raw.splitlines() if line.strip()]
        found = [row for row in found if row['question_id'] in selected]
        if len(found) != 7 or {row['question_id'] for row in found} != selected:
            raise ValueError('Poetry membership differs')
        for row in found:
            if row['verdict'] != 'YES':
                raise ValueError('Poetry raw state differs')
            collected['poetry'][row['question_id']].append(row)
    cases = {item['case'] for item in index['cases']}
    if len(cases) != 51:
        raise ValueError('Unexpected fiction population')
    seen = set()
    for batch in index['batch_positions']:
        wanted = selected.intersection(batch['question_ids'])
        if not wanted:
            continue
        case, number = batch['case'], batch['batch']
        if case not in cases:
            raise ValueError('Unknown case')
        path = args.fiction_root / f'case-{case:03d}/cwr-run/responses/batch-{number:04d}.json'
        checkpoint = json.loads(load(path, batch['checkpoint_sha256']))
        rows = [row for row in checkpoint['normalized_verdicts'] if row['question_id'] in wanted]
        if len(rows) != len(wanted) or {row['question_id'] for row in rows} != wanted:
            raise ValueError('Fiction membership differs')
        for row in rows:
            key = (case, row['question_id'])
            if key in seen or row['verdict'] != 'NO':
                raise ValueError('Fiction duplicate or raw state differs')
            seen.add(key)
            collected['fiction'][row['question_id']].append(row)
    if len(seen) != 51 * 7 or any(len(collected['poetry'][q]) != 11 for q in selected):
        raise ValueError('Selected population incomplete')
    output = {'policy': 'cwr_cross_form_note_evidence_metadata_public_v1',
              'source_sha256': {'finding': FINDING_PIN, 'poetry_mechanics': POETRY_PIN, 'fiction_checkpoint_index': INDEX_PIN},
              'scope': {'criteria': 7, 'poetry_cases': 11, 'fiction_cases': 51},
              'by_criterion': {q: {cohort: summarize(collected[cohort][q]) for cohort in ('poetry', 'fiction')}
                               for q in sorted(selected)},
              'limitations': ['Outcome-selected descriptive cohorts and shared texts/contexts; not an experiment.',
                              'Nonempty fields and different notes do not establish truthful or relevant grounding.',
                              'Exact duplicate counting is case-sensitive and does not detect paraphrase or shared templates.',
                              'Fiction data are saved normalized checkpoint records; poetry data are saved verdict records.',
                              'Complete source artifacts and human-reference ratings are not read; saved evidence fields and notes, which may include excerpts, are decoded locally.',
                              'No model calls or held attempts are accessed.']}
    raw = (json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    sys.stdout.buffer.write(raw)


if __name__ == '__main__':
    main()
