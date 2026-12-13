"""Analyze a joined comparison prefix; retain both display orders and gaps."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent / 'ttcw-publication-clone-20261204/repo'
RUNNER_SHA = '634f61ee93930523f8b6bbf52e99ddc211a36a7b55b6fd2021f0fe4bfbc6452a'
ORDER_SHA = '1779a939b54e9d822787d55c150157032154178a95e33ae7171fb8277b1b9a36'


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Source hash differs: ' + path.name)
    return raw


def main():
    global HERE, REPO
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--terminal-sha256', required=True)
    parser.add_argument('--plan-sha256', required=True)
    args = parser.parse_args()
    HERE = args.data_root.resolve()
    REPO = args.repo.resolve()
    sys.path.insert(0, str(HERE))
    plan = json.loads(checked(HERE / 'comparison-plan-v2.json', args.plan_sha256))
    if plan.get('policy') != 'cross_form_revision_pairwise_plan_v2':
        raise ValueError('Comparison policy differs')
    checked(HERE / 'revision-freeze-v1.json', plan['revision_freeze_sha256'])
    requests = plan['requests']
    states = plan['case_states']
    if (set(states) != set(map(str, range(1, 7)))
            or any(v not in ('compare', 'identical_revisions', 'missing_revision') for v in states.values())
            or len(requests) != plan['planned_requests']
            or {(r['case'], r['order']) for r in requests}
            != {(int(i), order) for i, state in states.items() if state == 'compare' for order in ('forward', 'reverse')}):
        raise ValueError('Comparison membership differs')
    root = HERE / 'live-comparisons-v1'
    terminal = json.loads(checked(root / 'terminal.json', args.terminal_sha256))
    if terminal.get('planned') != len(requests) or terminal.get('status') not in ('completed', 'stopped_on_failure'):
        raise ValueError('Unexpected terminal')
    if json.loads((root / 'started.json').read_bytes()).get('plan_sha256') != args.plan_sha256:
        raise ValueError('Run start differs')
    checked(REPO / 'src/hbqrs/codex_receipts_v8.py', 'c9abfe3e95613b37b2d0ef28c42a0ca8a5a0862d5b4517f600c013e1e508cc77')
    checked(HERE / 'run_comparisons_v2.py', RUNNER_SHA)
    checked(HERE / 'pairwise_order_v1.py', ORDER_SHA)
    sys.path.insert(0, str(REPO / 'src'))
    from hbqrs import codex_receipts_v8
    import run_comparisons_v2
    from pairwise_order_v1 import reconcile_pairwise_orders
    cases = {i: {'forward': None, 'reverse': None} for i in range(1, 7)}
    completed, saw_missing = 0, False
    for ordinal, row in enumerate(requests, 1):
        expected = ('generic', 'cwr_derived') if row['order'] == 'forward' else ('cwr_derived', 'generic')
        if (row.get('ordinal') != ordinal or (row['first_condition'], row['second_condition']) != expected
                or sha256(row['prompt'].encode('utf-8')).hexdigest() != row['prompt_sha256']):
            raise ValueError('Comparison prompt or display binding differs')
        out = root / f'request-{ordinal:02d}'
        if not (out / 'completed.json').exists():
            saw_missing = True
            continue
        if saw_missing:
            raise ValueError('Completed request follows missing request')
        saved = json.loads((out / 'completed.json').read_bytes())
        if (saved.get('ordinal'), saved.get('case'), saved.get('order')) != (ordinal, row['case'], row['order']):
            raise ValueError('Comparison identity differs')
        start = json.loads((out / 'started.json').read_bytes())
        if start.get('ordinal') != ordinal or start.get('attempt') != 1 or start.get('prompt_sha256') != row['prompt_sha256']:
            raise ValueError('Request start differs')
        provider = json.loads((out / 'provider.json').read_bytes())
        message = (out / provider['provider_artifacts']['codex_message']['path']).resolve()
        if not message.is_relative_to(out.resolve()):
            raise ValueError('Message path escapes request')
        final = message.read_bytes()
        codex_receipts_v8.verify(out, provider, prompt=row['prompt'], model='gpt-6.1-sol', reasoning='high', final_raw=final)
        answer = run_comparisons_v2.parse_response(final)
        if answer != saved.get('answer'):
            raise ValueError('Saved result differs')
        cases[row['case']][row['order']] = answer
        completed += 1
    if completed != terminal.get('completed') or (terminal['status'] == 'completed' and completed != len(requests)):
        raise ValueError('Terminal/completed count differs')
    counts, dispositions = {}, {}
    for dimension in ('overall', 'voice'):
        tally = Counter()
        for case, orders in cases.items():
            state = states[str(case)]
            if state == 'identical_revisions':
                status = 'IDENTICAL_REVISIONS'
            elif state == 'missing_revision':
                status = 'MISSING_REVISION'
            else:
                first = None if orders['forward'] is None else orders['forward'][dimension]
                second = None if orders['reverse'] is None else orders['reverse'][dimension]
                status = reconcile_pairwise_orders(first, second)['status']
            tally[status] += 1
            dispositions.setdefault(case, {})[dimension] = status
        counts[dimension] = dict(sorted(tally.items()))
    defect_counts = {'generic': Counter(), 'cwr_derived': Counter()}
    for case, orders in cases.items():
        state = states[str(case)]
        for condition in ('generic', 'cwr_derived'):
            if state == 'identical_revisions':
                outcome = 'NOT_ASSESSED_IDENTICAL'
            elif state == 'missing_revision':
                outcome = 'MISSING_REVISION'
            elif orders['forward'] is None or orders['reverse'] is None:
                outcome = 'MISSING_ORDER'
            else:
                forward_field = 'introduced_defects_a' if condition == 'generic' else 'introduced_defects_b'
                reverse_field = 'introduced_defects_b' if condition == 'generic' else 'introduced_defects_a'
                first, second = orders['forward'][forward_field], orders['reverse'][reverse_field]
                outcome = first if first == second else 'ORDER_DISAGREEMENT'
            defect_counts[condition][outcome] += 1
            dispositions.setdefault(case, {})['introduced_defects_' + condition] = outcome
    result = {'policy': 'cross_form_revision_pairwise_analysis_v2', 'plan_sha256': args.plan_sha256,
              'terminal_sha256': args.terminal_sha256, 'planned_roots': 6, 'maximum_order_slots': 12, 'planned_requests': len(requests),
              'completed_requests': completed, 'original_a': 'generic', 'original_b': 'cwr_derived',
              'counts': counts, 'introduced_defect_counts': {k: dict(sorted(v.items())) for k, v in defect_counts.items()},
              'dispositions_private': dispositions, 'answers_private': cases,
              'limits': 'Synthetic, selected development roots and same-model paired evaluations; not human preference, causal proof, independent provider authentication or candidate promotion. Original command join remains separate.'}
    for key in ('answers_private', 'dispositions_private'):
        result.pop(key, None)
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))



if __name__ == '__main__':
    main()
