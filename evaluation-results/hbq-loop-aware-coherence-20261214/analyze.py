"""Replay a joined loop-aware run and compare it with the saved direct baseline."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import random
import runpy

ROOT = Path(__file__).resolve().parent
VIS = ROOT.parent
SOURCE = VIS / 'nextchapter-coherence-20261214'
PLAN_SHA = 'c0e9f6bf38da55d61b30a9ec94a36f1c7ad61afc34f88c4a18eb3ffc0cc10cb0'
RUNNER_SHA = 'aa86e730103e7e2e9f6aa8abf4f0864dc3cd54c9e2ba4ddd9d460a8ff89cb47e'
SOURCE_RUNNER_SHA = '83ed16ef3b61c418e437fe32faa9a3fd2cf8fbe2b104e5ed0852ec88f9cac55c'
PRED_SHA = 'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da'
REFERENCE_SHA = '779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67'
PRIOR_SHA = 'c832316dbbb94f382b45d6814e5493ff21e48df4d69bb5a541a226e272a84c29'
SESSION = 69075
FIRST = 2139
OUTPUT = ROOT / 'live-loop-judge-v1'

def sha(raw):
    return sha256(raw).hexdigest()

def read(path, expected):
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError('Changed input: ' + path.name)
    return data

def load(path, expected):
    return json.loads(read(path, expected))

def save(path, value):
    data = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + '\n').encode('utf8')
    with path.open('xb') as fp:
        fp.write(data); fp.flush(); os.fsync(fp.fileno())
    return sha(data)

def sgn(value):
    return (value > 0) - (value < 0)

def interval(diffs):
    rng = random.Random(20261214)
    n = len(diffs)
    ordered = sorted(float(sum((diffs[rng.randrange(n)] for _ in range(n)), Fraction()) / n) for _ in range(2000))
    return [ordered[49], ordered[1949]]

def replay(join_sha):
    plan = load(ROOT / 'prepared-private-v1/plan.json', PLAN_SHA)
    read(ROOT / 'run.py', RUNNER_SHA)
    join = load(ROOT / 'original-join.json', join_sha)
    if (join.get('joined') is not True or join.get('session_id') != SESSION or join.get('exit_code') != 0
            or not isinstance(join.get('tool_chunk_id'), str) or not join['tool_chunk_id']
            or join.get('plan_sha256') != PLAN_SHA or join.get('launcher_sha256') != RUNNER_SHA):
        raise ValueError('Original process join is missing or does not prove successful completion')
    started = load(OUTPUT / 'started.json', join['started_sha256'])
    terminal = load(OUTPUT / 'terminal.json', join['terminal_sha256'])
    if (started.get('plan_sha256') != PLAN_SHA or started.get('launcher_sha256') != RUNNER_SHA
            or started.get('first_position') != FIRST or started.get('prior_sha256') != PRIOR_SHA
            or started.get('automatic_resend') is not False or terminal.get('status') != 'completed'
            or terminal.get('completed') != 32 or terminal.get('automatic_resend') is not False
            or terminal.get('old_positions_released') is not False or (OUTPUT / 'held.json').exists()):
        raise ValueError('Original terminal binding differs')
    oldpath = SOURCE / 'run_chapter_v1.py'
    read(oldpath, SOURCE_RUNNER_SHA)
    old = runpy.run_path(str(oldpath))
    checked_runtime = old['RUNTIME'] / 'src/hbqrs'
    read(checked_runtime / 'runner.py', old['RUNNER_SHA'])
    read(checked_runtime / 'codex_receipts_v8.py', old['READER_SHA'])
    _, _, receipt, binding, _ = old['bind_runtime']()
    if binding['wrapped_sha256'] != started['instruction_binding_sha256']:
        raise ValueError('Native instruction binding changed')
    rows = []
    prior = PRIOR_SHA
    seen = set()
    for n, row in enumerate(plan['cases'], 1):
        path = ROOT / f'capacity{FIRST+n-1}-chapter-loop-judge-dev-v1.json'
        raw = path.read_bytes(); allocation = json.loads(raw)
        required = {'position': FIRST+n-1, 'prior_sha256': prior, 'plan_sha256': PLAN_SHA,
                    'case': n, 'arm': 'loop_aware_direct', 'batch': 1, 'prompt_sha256': row['prompt_sha256'],
                    'schema_sha256': plan['schema_sha256'], 'serial': True, 'automatic_resend': False,
                    'old_positions_released': False}
        if any(allocation.get(k) != v for k, v in required.items()):
            raise ValueError('Allocation chain differs')
        prior = sha(raw)
        case = OUTPUT / f'case-{n:03d}'
        seal = json.loads((case / 'completed.json').read_bytes())
        if (seal.get('case') != n or seal.get('last_position') !=
                {'position': FIRST+n-1, 'path': str(path), 'sha256': prior}):
            raise ValueError('Completion seal differs')
        provider = load(case / 'provider.json', seal['provider_sha256'])
        artifact = provider['provider_artifacts']['codex_message']
        message = (case / artifact['path']).resolve(strict=True)
        if not message.is_relative_to(case.resolve()):
            raise ValueError('Message escapes result directory')
        raw = read(message, seal['response_sha256'])
        if len(raw) != artifact['bytes'] or sha(raw) != artifact['sha256']:
            raise ValueError('Message artifact differs')
        prompt = read(ROOT / 'prepared-private-v1' / f'prompt-{n:03d}.txt', row['prompt_sha256']).decode('utf8')
        read(case / 'schema.json', plan['schema_sha256'])
        receipt.verify(case, provider, prompt=prompt, model='gpt-6.1-sol', reasoning='high', final_raw=raw)
        native_id = provider['reported']['session_id']
        if not isinstance(native_id, str) or not native_id or native_id in seen:
            raise ValueError('Missing or repeated native session')
        seen.add(native_id)
        answer = json.loads(raw)
        if (set(answer) != {'coherence', 'recurrence', 'reason'}
                or not (answer['coherence'] is None or type(answer['coherence']) is int and 1 <= answer['coherence'] <= 5)
                or answer['recurrence'] not in ('none', 'functional', 'unproductive_loop', 'unclear')
                or not isinstance(answer['reason'], str) or not 1 <= len(answer['reason']) <= 1500):
            raise ValueError('Response classification differs')
        rows.append({'ordinal': n, 'original_ordinal': row['original_ordinal'], 'population': row['population'],
                     'context_ordinal': row['context_ordinal'], 'case_id': row['case_id'],
                     'story_sha256': row['story_sha256'], 'condition_sha256': row['condition_sha256'],
                     'coherence': answer['coherence'], 'recurrence': answer['recurrence'],
                     'response_sha256': seal['response_sha256'], 'provider_sha256': seal['provider_sha256']})
    if terminal['latest_allocated_position']['sha256'] != prior or terminal['latest_allocated_position']['position'] != FIRST + 31:
        raise ValueError('Terminal allocation does not bind the verified chain')
    return rows, join

def summarize(rows):
    baseline = load(SOURCE / 'predictions-v1.private.json', PRED_SHA)['cases']
    references = load(SOURCE / 'references-released_scalar_coherence_v1.private.json', REFERENCE_SHA)['cases']
    groups = defaultdict(list); categories = defaultdict(Counter)
    for row in rows:
        p, r = baseline[row['original_ordinal']-1], references[row['original_ordinal']-1]
        for key in ('population', 'context_ordinal', 'case_id', 'story_sha256', 'condition_sha256'):
            if row[key] != p[key] or row[key] != r[key]:
                raise ValueError('Saved baseline or reference identity differs')
        categories[row['population']][row['recurrence']] += 1
        if row['coherence'] is not None and p['direct'] is not None and r['state'] == 'accepted':
            groups[row['population'], row['context_ordinal']].append((row, p, r))
    result = {}
    for pop in ('crowdsource', 'inhouse'):
        counts = Counter(); credits = defaultdict(list); diffs = []
        for (panel, _), group in groups.items():
            if panel != pop:
                continue
            context = defaultdict(list)
            for (a, p, r), (b, q, s) in combinations(group, 2):
                human = sgn(Fraction(r['target']) - Fraction(s['target']))
                if not human:
                    counts['reference_ties'] += 1
                    continue
                counts['strict_pairs'] += 1
                for name, x, y in (('new', a['coherence'], b['coherence']), ('baseline', p['direct'], q['direct'])):
                    d = human * sgn(x-y)
                    counts[name + ('_correct' if d > 0 else '_wrong' if d < 0 else '_ties')] += 1
                    context[name].append((Fraction(0), Fraction(1, 2), Fraction(1))[d+1])
            if context:
                averages = {name: sum(v, Fraction())/len(v) for name, v in context.items()}
                for name, value in averages.items():
                    credits[name].append(value)
                diffs.append(averages['new'] - averages['baseline'])
        cases = sum(len(group) for (panel, _), group in groups.items() if panel == pop)
        result[pop] = {'planned_cases': 16, 'common_cases': cases, 'planned_contexts': 4,
                       'evaluable_contexts': len(diffs), 'planned_pairs': 24, 'counts': dict(counts),
                       'recurrence_categories_all_completed': dict(categories[pop]),
                       'equal_context_credit': {k: float(sum(v, Fraction())/len(v)) for k, v in credits.items()},
                       'new_minus_baseline': None if not diffs else {'difference': float(sum(diffs, Fraction())/len(diffs)),
                           'paired_context_bootstrap_95_percent': interval(diffs)}}
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--join-sha256', required=True)
    args = parser.parse_args()
    if (ROOT / 'predictions-private-v1.json').exists() or (ROOT / 'aggregate-v1.json').exists():
        raise ValueError('Existing result needs reconciliation; no overwrite')
    rows, join = replay(args.join_sha256)
    prediction_hash = save(ROOT / 'predictions-private-v1.json', {'policy': 'loop_judge_predictions_v1',
        'join_sha256': args.join_sha256, 'plan_sha256': PLAN_SHA, 'rows': rows})
    result = {'policy': 'loop_judge_development_aggregate_v1', 'plan_sha256': PLAN_SHA,
        'join_sha256': args.join_sha256, 'terminal_sha256': join['terminal_sha256'],
        'prediction_sha256': prediction_hash, 'analysis_sha256': sha(Path(__file__).read_bytes()),
        'bootstrap': '2000 paired context resamples, seed 20261214; descriptive only',
        'limitation': 'Repetition-enriched, previously opened development data; four contexts per population; released scalar aggregation unspecified.',
        'populations': summarize(rows)}
    aggregate_hash = save(ROOT / 'aggregate-v1.json', result)
    print(json.dumps({'predictions_sha256': prediction_hash, 'aggregate_sha256': aggregate_hash, 'populations': result['populations']}))

if __name__ == '__main__':
    main()
