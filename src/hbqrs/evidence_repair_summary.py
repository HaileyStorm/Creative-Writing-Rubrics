"""Summarize recorded evidence repairs without modifying a grading run."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


def summarize(run_dir: str | Path, *, expected_head: str | None = None) -> dict:
    """Inspect the saved checkpoint chain; this is not full run verification."""
    response_dir = Path(run_dir) / 'responses'
    paths = [p for p in response_dir.glob('batch-*.json') if re.fullmatch(r'batch-\d{4,}\.json', p.name)]
    paths.sort(key=lambda p: int(p.stem.split('-')[1]))
    if not paths:
        raise ValueError('No saved batch checkpoints found')
    previous = None
    counts = Counter()
    unknown = 0
    for number, path in enumerate(paths, 1):
        if path.name != f'batch-{number:04d}.json':
            raise ValueError('Batch checkpoints are not consecutive from one')
        raw = path.read_bytes()
        batch = json.loads(raw)
        if not isinstance(batch, dict) or batch.get('batch') != number or batch.get('previous_checkpoint_sha256') != previous:
            raise ValueError('Saved checkpoint chain is inconsistent')
        previous = hashlib.sha256(raw).hexdigest()
        if 'normalization_audit' not in batch:
            unknown += 1
            continue
        audit = batch['normalization_audit']
        if not isinstance(audit, list):
            raise ValueError('Normalization audit is malformed')
        for item in audit:
            if not isinstance(item, dict) or not isinstance(item.get('question_id'), str) or not item['question_id']:
                raise ValueError('Normalization audit entry is malformed')
            if (item.get('from'), item.get('to'), item.get('reason')) != ('exact_quote', 'summary', 'not_verbatim'):
                raise ValueError('Unsupported normalization audit entry')
            counts[item['question_id']] += 1
    if expected_head is not None:
        if not re.fullmatch(r'[0-9a-f]{64}', expected_head):
            raise ValueError('Expected checkpoint hash must be lowercase SHA-256')
        if previous != expected_head:
            raise ValueError('Final checkpoint does not match expected hash')
    return {
        'policy': 'recorded_evidence_repairs_v1',
        'batches_inspected': len(paths), 'batches_without_audit': unknown,
        'recorded_repairs': sum(counts.values()), 'repairs_by_question': dict(sorted(counts.items())),
        'final_checkpoint_sha256': previous, 'expected_head_matched': None if expected_head is None else True,
        'limitations': 'Summarizes saved checkpoint declarations; it does not verify the full run, provider, evidence truth, source text or completeness. A missing audit is unknown, not zero. A repaired quotation is a summary, not an exact quote or proof the verdict is wrong.',
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_dir', type=Path)
    parser.add_argument('--expected-head', help='Expected last checkpoint SHA-256, if known')
    args = parser.parse_args()
    try:
        result = summarize(args.run_dir, expected_head=args.expected_head)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        parser.exit(1, f'{error}\n')
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
