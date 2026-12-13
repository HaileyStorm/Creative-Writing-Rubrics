"""Summarize a saved targeted-criterion prefix without opening source prose."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALUES = {'YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS'}


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return raw


def main():
    global HERE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--plan-sha256', required=True)
    parser.add_argument('--terminal-sha256', required=True)
    args = parser.parse_args()
    HERE = args.data_root.resolve()
    plan = json.loads(checked(HERE / 'targeted-frozen-v1/plan.json', args.plan_sha256))
    terminal = json.loads(checked(HERE / 'live-targeted-v1/terminal.json', args.terminal_sha256))
    if plan.get('policy') != 'revision_targeted_criterion_v1' or terminal.get('status') not in ('completed', 'stopped_on_failure'):
        raise ValueError('Unexpected plan or terminal')
    requests = plan['requests_private']
    if terminal.get('planned') != len(requests):
        raise ValueError('Terminal count differs')
    roots = {str(i): {'generic': 'MISSING', 'cwr_derived': 'MISSING',
                       'identical_revision': plan['case_states'][str(i)] == 'identical'}
             for i in range(1, 7)}
    completed, missing_seen = 0, False
    for row in requests:
        directory = HERE / 'live-targeted-v1' / f"request-{row['ordinal']:02d}"
        path = directory / 'completed.json'
        if not path.exists():
            missing_seen = True
            continue
        if missing_seen:
            raise ValueError('Completed record after a missing record')
        saved = json.loads(path.read_bytes())
        if (saved['ordinal'], saved['case'], saved['conditions']) != (row['ordinal'], row['case'], row['conditions']):
            raise ValueError('Saved result identity differs')
        raw = checked(directory / 'cwr/verdicts.jsonl', saved['verdicts_sha256'])
        values = [json.loads(line) for line in raw.splitlines() if line.strip()]
        if (len(values) != 1 or values[0]['question_id'] != row['question_id']
                or values[0]['verdict'] not in VALUES):
            raise ValueError('Unexpected CWR result')
        for condition in row['conditions']:
            roots[str(row['case'])][condition] = values[0]['verdict']
        completed += 1
    if completed != terminal.get('completed') or (terminal['status'] == 'completed' and completed != len(requests)):
        raise ValueError('Completed count differs from terminal')
    counts = Counter((v['generic'], v['cwr_derived']) for v in roots.values())
    result = {'policy': 'revision_targeted_criterion_summary_v1', 'plan_sha256': args.plan_sha256,
        'terminal_sha256': args.terminal_sha256, 'terminal_status': terminal['status'],
        'planned_roots': 6, 'physical_requests_planned': len(requests), 'physical_requests_completed': completed,
        'roots': roots,
        'paired_states': [{'generic': a, 'cwr_derived': b, 'roots': n}
                          for (a, b), n in sorted(counts.items())],
        'limitations': 'Source roots were selected after viewing prior critiques. Shared results for identical revisions are not independent judgments. This summary binds saved runner outputs, not an original-handle join, human validation, generalization or a causal effect.'}
    for key in ('roots',):
        result.pop(key, None)
    result['assessment_requests_planned'] = result.pop('physical_requests_planned')
    result['assessment_requests_completed'] = result.pop('physical_requests_completed')
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))



if __name__ == '__main__':
    main()
