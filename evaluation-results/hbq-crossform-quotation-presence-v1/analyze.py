"""Check saved exact-quote fields against their pinned source and rendered input.

Only aggregate counts are emitted. Source, prompt, evidence and note text stay
local. This checks literal presence, not the relevance or truth of a judgment.
"""
from collections import Counter, defaultdict
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

PINS = {'finding': '7845c21f30220b480ae11c751575d959ddef95a535ae2d89c97b373d685adaac',
        'fiction_index': '5668b494a0bd0d7b5b89d0273ba54bf134430181740401c6cf39d557082a4d62',
        'poetry_gate': 'a0c5a7b2084a74d3672468abe48ace249bf8452facd26498c36204bc128f2c61'}


def read(path, expected=None):
    raw = path.read_bytes()
    if expected and sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return raw


def described_text(descriptor):
    raw = read(Path(descriptor['path']), descriptor['sha256'])
    if len(raw) != descriptor['bytes']:
        raise ValueError('Input size differs')
    return raw.decode('utf-8-sig')


def prepare_run(run_path, expected=None):
    config = json.loads(read(run_path, expected))['configuration']
    artifact = described_text(config['artifact'])
    contexts = [described_text(item) for item in config['contexts']]
    return config, artifact, contexts


def check_prompt(raw, config, artifact, contexts):
    text = raw.decode('utf-8')
    artifact_block = f"## Artifact: {config['artifact']['name']}\n\n{artifact.rstrip()}\n\n## Questions\n\n```json\n"
    if artifact_block not in text:
        raise ValueError('Presented artifact block differs')
    for item, context in zip(config['contexts'], contexts, strict=True):
        if f"## Context: {item['name']}\n\n{context.rstrip()}" not in text:
            raise ValueError('Presented context block differs')


def classify(row, checkpoint, artifact, contexts):
    evidence = row['evidence']
    quotes = [item['exact_quote'] for item in evidence
              if isinstance(item.get('exact_quote'), str) and item['exact_quote'].strip()]
    summaries = [item['summary'] for item in evidence
                 if isinstance(item.get('summary'), str) and item['summary'].strip()]
    repairs = [item for item in checkpoint.get('normalization_audit', [])
               if item.get('question_id') == row['question_id'] and item.get('reason') == 'not_verbatim']
    input_sources = (artifact, *contexts)
    presented_sources = (artifact.rstrip(), *(context.rstrip() for context in contexts))
    return {
        'records': 1,
        'records_without_quote': int(not quotes),
        'records_without_quote_with_summary': int(not quotes and bool(summaries)),
        'records_with_quote': int(bool(quotes)),
        'records_with_any_quote_missing_original_sources': int(any(not any(q in source for source in input_sources) for q in quotes)),
        'records_with_any_quote_missing_presented_sources': int(any(not any(q in source for source in presented_sources) for q in quotes)),
        'records_with_quote_only_in_context': int(bool(quotes) and all(q not in artifact.rstrip() and any(q in c.rstrip() for c in contexts) for q in quotes)),
        'records_with_not_verbatim_audit': int(bool(repairs)),
        'records_without_quote_with_not_verbatim_audit': int(not quotes and bool(repairs)),
        'quote_fields': len(quotes),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('finding', 'fiction-index', 'poetry-gate', 'fiction-root', 'poetry-root'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    finding = json.loads(read(args.finding, PINS['finding']))
    selected = {row['question_id'] for row in finding['criteria']}
    index = json.loads(read(args.fiction_index, PINS['fiction_index']))
    gate = json.loads(read(args.poetry_gate, PINS['poetry_gate']))
    if len(selected) != 7 or len(index['cases']) != 51 or len(gate['items']) != 11:
        raise ValueError('Unexpected population')
    counters = {cohort: defaultdict(Counter) for cohort in ('poetry', 'fiction')}
    seen = {'poetry': set(), 'fiction': set()}

    def consume(cohort, case, checkpoint, raw_prompt, config, artifact, contexts):
        if sha256(raw_prompt).hexdigest() != checkpoint['base_prompt_sha256'] or checkpoint['base_prompt_sha256'] != checkpoint['effective_prompt_sha256']:
            raise ValueError('Prompt binding differs')
        check_prompt(raw_prompt, config, artifact, contexts)
        for row in checkpoint['normalized_verdicts']:
            qid = row['question_id']
            if qid not in selected:
                continue
            key = (case, qid)
            if key in seen[cohort] or row['verdict'] != ('YES' if cohort == 'poetry' else 'NO'):
                raise ValueError('Duplicate or changed saved state')
            seen[cohort].add(key)
            counters[cohort][qid].update(classify(row, checkpoint, artifact, contexts))

    positions = defaultdict(list)
    for row in index['batch_positions']:
        if selected.intersection(row['question_ids']):
            positions[row['case']].append(row)
    for case in index['cases']:
        case_id = case['case']
        run = args.fiction_root / f'case-{case_id:03d}/cwr-run'
        config, artifact, contexts = prepare_run(run / 'run.json')
        for position in positions[case_id]:
            n = position['batch']
            checkpoint = json.loads(read(run / f'responses/batch-{n:04d}.json', position['checkpoint_sha256']))
            prompt = gzip.decompress(read(run / f'responses/batch-{n:04d}.prompt.txt.gz'))
            if sha256(prompt).hexdigest() != position['prompt_sha256']:
                raise ValueError('Indexed prompt differs')
            consume('fiction', case_id, checkpoint, prompt, config, artifact, contexts)

    for item in gate['items']:
        case_id = item['directory']
        run = args.poetry_root / case_id / 'cwr'
        run_rel = f'{case_id}/cwr/run.json'
        config, artifact, contexts = prepare_run(run / 'run.json', gate['files'][run_rel]['sha256'])
        for checkpoint_path in sorted((run / 'responses').glob('batch-[0-9][0-9][0-9][0-9].json')):
            rel = f'{case_id}/cwr/responses/{checkpoint_path.name}'
            checkpoint = json.loads(read(checkpoint_path, gate['files'][rel]['sha256']))
            if not selected.intersection(checkpoint['question_ids']):
                continue
            n = checkpoint['batch']
            prompt_rel = f'{case_id}/cwr/responses/batch-{n:04d}.prompt.txt.gz'
            prompt = gzip.decompress(read(args.poetry_root / prompt_rel, gate['files'][prompt_rel]['sha256']))
            consume('poetry', case_id, checkpoint, prompt, config, artifact, contexts)
    if len(seen['poetry']) != 77 or len(seen['fiction']) != 357:
        raise ValueError('Selected checkpoint population incomplete')
    result = {'policy': 'cwr_cross_form_exact_quote_source_presence_v1',
              'source_sha256': PINS,
              'scope': {'criteria': 7, 'poetry_cases': 11, 'fiction_cases': 51},
              'by_criterion': {q: {cohort: dict(sorted(counters[cohort][q].items())) for cohort in ('poetry','fiction')}
                               for q in sorted(selected)},
              'limits': ['Exact string containment is not semantic relevance, sufficiency, correctness or human validation.',
                         'No-quote records can carry summaries; summary truth is not assessed.',
                         'Source and context blocks are checked in saved prompts; fiction run manifests are observed rather than independently pinned by the checkpoint index. This is not independent provider or historical binary attestation.',
                         'Post-result selected small, nonmatched cohorts; do not infer causality or population rates.',
                         'Complete artifact and context text plus saved prompt and evidence were read locally; nothing textual is emitted.']}
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    sys.stdout.buffer.write(raw)


if __name__ == '__main__':
    main()
