"""Certify Next Chapter predictions from the joined original run, without rating access."""
import argparse
from fractions import Fraction
import hashlib
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
VIS = ROOT.parent
PLAN_SHA = 'bc1f1bca1c62b4910d528c529359c59e3aa84a1c3fde7620da6dfcfed0fc6978'
PROTOCOL_SHA = '0dc6e88d6d42d7b0e66ad7b5a7ec102e65108cc7942a871129cbca62736ffbb2'
SELECTION_SHA = '8c14178a334b5dd00c8f875575a66036142b0b44a4f5a706f4699e872a9dfea2'
LAUNCHER_SHA = '83ed16ef3b61c418e437fe32faa9a3fd2cf8fbe2b104e5ed0852ec88f9cac55c'
IDEST_FREEZER_SHA = '717f84b696cc389a9fa228e930d3fb4bbf191c863caf1d9c377679e3e7d5e427'
PRIOR_SHA = '46711d55efc2e39addcb6e3c978db59a5aaaa1f9fa6c8ce354929799d2b68058'
PRIOR_PATH = VIS / 'poetry-vividness-pilot-20261214/capacity1946-poetry-vividness-v1.json'
SESSION = 1989
FIRST_POSITION = 1947
N_CASES = 96
JOIN_NAME = 'original-join.json'
JOIN_POLICY = 'nextchapter_coherence_original_join_v1'
FREEZE_NAME = 'predictions-v1.private.json'
POLICY = 'nextchapter_coherence_prediction_freeze_v1'
HEX64 = re.compile(r'[0-9a-f]{64}')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    if not isinstance(value, str) or not HEX64.fullmatch(value):
        raise ValueError('Expected an exact lowercase SHA-256')
    return value


def pinned_source(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError('Changed source: ' + path.name)
    scope = {'__file__': str(path), '__name__': '_nextchapter_replay'}
    exec(compile(raw, str(path), 'exec'), scope)
    return scope


def load_study():
    base = pinned_source(VIS / 'idest-holdout-20261214/freeze_holdout.py', IDEST_FREEZER_SHA)
    launcher = pinned_source(ROOT / 'run_chapter_v1.py', LAUNCHER_SHA)
    plan, _ = launcher['check_inputs']()
    return base, launcher, plan


def verify_join(join_sha, base, launcher):
    load = base['load']
    join = load(ROOT / JOIN_NAME, digest(join_sha))
    terminal_name = join.get('terminal_name')
    if (join.get('policy') != JOIN_POLICY or join.get('joined') is not True
            or type(join.get('session_id')) is not int or join['session_id'] != SESSION
            or type(join.get('exit_code')) is not int
            or not isinstance(join.get('tool_chunk_id'), str) or not join['tool_chunk_id'].strip()
            or join.get('plan_sha256') != PLAN_SHA or join.get('launcher_sha256') != LAUNCHER_SHA
            or terminal_name not in ('terminal.json', 'held.json')
            or (join['exit_code'] == 0) != (terminal_name == 'terminal.json')):
        raise ValueError('Original Next Chapter process join differs')
    run = launcher['OUTPUT']
    started = load(run / 'started.json', digest(join.get('started_sha256')))
    terminal = load(run / terminal_name, digest(join.get('terminal_sha256')))
    expected = {
        'plan_sha256': PLAN_SHA,
        'launcher_sha256': LAUNCHER_SHA,
        'instruction_binding_sha256': launcher['INSTRUCTION_SHA'],
        'prior_sha256': PRIOR_SHA,
        'prior_path': str(PRIOR_PATH),
        'first_position': FIRST_POSITION,
        'automatic_resend': False,
        'presentation': 'CWR uses native field rstrip formatting; direct uses exact decoded fields',
    }
    held = terminal_name == 'held.json'
    alternate = 'terminal.json' if held else 'held.json'
    count = terminal.get('completed')
    if (os.path.lexists(run / alternate) or started != expected
            or started['automatic_resend'] is not False
            or terminal.get('automatic_resend') is not False
            or terminal.get('old_positions_released') is not False
            or type(count) is not int or not 0 <= count <= N_CASES):
        raise ValueError('Run provenance, disposition or no-resend invariants differ')
    if held:
        if (count >= N_CASES or type(terminal.get('case')) is not int
                or terminal['case'] != count + 1
                or 'position_attempted' not in terminal or terminal['position_attempted'] is not None):
            raise ValueError('Held run has an ambiguous allocation write; preserve evidence and reconcile')
    elif count != N_CASES or terminal.get('status') != 'completed':
        raise ValueError('Successful run did not complete all cases')
    minimum = {f'case-{n:03d}' for n in range(1, count + 1)}
    maximum = minimum | ({f'case-{count+1:03d}'} if held else set())
    actual = {p.name: p for p in run.glob('case-*')}
    if not minimum <= actual.keys() <= maximum or any(not p.is_dir() or p.is_symlink() for p in actual.values()):
        raise ValueError('Unexpected case evidence beyond the terminal prefix')
    if held and os.path.lexists(run / f'case-{count+1:03d}' / 'completed.json'):
        raise ValueError('Held case has a completion seal; reconcile before freezing')
    return started, terminal, join


def allocation_chain(started, terminal, plan, base, launcher):
    load, read, decode = (base[name] for name in ('load', 'read', 'decode'))
    prior = load(PRIOR_PATH, PRIOR_SHA)
    if (prior.get('position') != FIRST_POSITION - 1
            or prior.get('old_positions_released') is not False):
        raise ValueError('Retained predecessor allocation differs')
    tag = launcher['ALLOCATION_TAG']
    paths = list(ROOT.glob(f'capacity*-{tag}.json'))
    completed = terminal['completed']
    if not 2 * completed <= len(paths) <= min(2 * completed + 2, N_CASES * 2):
        raise ValueError('Allocation count differs')
    expected_names = {f'capacity{n}-{tag}.json' for n in range(FIRST_POSITION, FIRST_POSITION + len(paths))}
    if {p.name for p in paths} != expected_names:
        raise ValueError('Noncontiguous allocation chain')
    pins, prior_sha = [], started['prior_sha256']
    for offset in range(len(paths)):
        position = FIRST_POSITION + offset
        path = ROOT / f'capacity{position}-{tag}.json'
        raw = read(path)
        entry = decode(raw)
        row = plan['cases'][offset // 2]
        arm = 'cwr' if offset % 2 == 0 else 'direct'
        schema = row['cwr_schema_sha256'] if arm == 'cwr' else plan['direct_schema_sha256']
        expected = {
            'position': position, 'limit': position, 'retained_prior_positions': position - 1,
            'prior_sha256': prior_sha, 'plan_sha256': PLAN_SHA, 'case': row['ordinal'],
            'arm': arm, 'batch': 1, 'prompt_sha256': row[f'{arm}_prompt_sha256'],
            'schema_sha256': schema, 'serial': True, 'automatic_resend': False,
            'old_positions_released': False,
        }
        if (expected != entry or entry['serial'] is not True or entry['automatic_resend'] is not False
                or entry['old_positions_released'] is not False
                or any(type(entry[k]) is not int for k in ('position', 'limit', 'retained_prior_positions', 'case', 'batch'))):
            raise ValueError('Allocation does not bind the planned request')
        prior_sha = sha(raw)
        pins.append({'position': position, 'path': str(path), 'sha256': prior_sha})
    if terminal.get('latest_allocated_position') != (pins[-1] if pins else None):
        raise ValueError('Terminal allocation differs from the retained tail')
    return pins


def load_replay(base, launcher, plan):
    runtime = launcher['RUNTIME']
    read = base['read']
    read(runtime / 'src/hbqrs/runner.py', plan['runner_sha256'])
    read(runtime / 'src/hbqrs/codex_receipts_v8.py', plan['reader_sha256'])
    registry_path = runtime / 'registry/all_modules.json'
    read(registry_path, plan['registry_sha256'])
    read(launcher['BUNDLE'], plan['bundle_sha256'])
    os.environ['HBQRS_ROOT'] = str(runtime)
    sys.path.insert(0, str(runtime / 'src'))
    from hbqrs import runner, codex_receipts_v8 as v8
    for module in (runner, v8):
        if not Path(module.__file__).resolve().is_relative_to((runtime / 'src').resolve()):
            raise ValueError('Replay module was loaded outside the frozen runtime')
    modules = runner.load_modules(registry_path)
    bundle = runner.resolve_bundle(runner.load_bundles(launcher['BUNDLE']), plan['bundle_id'])
    modules, bundle, audit = runner.materialize_weight_profile(modules, bundle, None)
    return runner, v8, modules, bundle, audit


def replay_cwr(case, row, plan, base, launcher, replay, seal):
    runner, v8, modules, bundle, audit = replay
    read, load, decode = (base[name] for name in ('read', 'load', 'decode'))
    cwr = case / 'cwr'
    story = launcher['study_input'](row['story_path'])
    context = launcher['study_input'](row['condition_path'])
    story_raw = read(story, row['story_sha256'])
    context_raw = read(context, row['condition_sha256'])
    if len(story_raw.decode('utf-8').split()) != row['words']:
        raise ValueError('Frozen word count differs')
    contract = load(launcher['PLAN'] / f"case-{row['ordinal']:03d}/contract.json", row['contract_sha256'])
    run = load(cwr / 'run.json')
    config = run['configuration']
    config_sha = run['config_sha256']
    expected_context = {'bytes': len(context_raw), 'name': context.name, 'path': str(context),
                        'sha256': row['condition_sha256']}
    if (sha(runner._json_bytes(config)) != config_sha
            or config['artifact_id'] != row['artifact_id'] or config['artifact']['sha256'] != row['story_sha256']
            or config['task_contract']['sha256'] != row['contract_sha256'] or config['contexts'] != [expected_context]
            or config['bundle_id'] != plan['bundle_id'] or config['batch_size'] != 12
            or config['model'] != plan['model'] or config['reasoning'] != plan['reasoning'] or config['provider'] != 'codex'
            or config['codex_receipt']['policy'] != v8.POLICY
            or config['codex_receipt']['model_catalog']['sha256'] != plan['catalog_sha256']
            or config['codex_receipt']['global_instructions']['wrapped_sha256'] != plan['instruction_sha256']
            or config['attempt_lifecycle_policy'] != 'terminal_sidecar_v1'
            or config['response_schema_mode'] != 'batch_question_ids_v1'
            or config['retry_policy'] != {'batch_attempts': 1}
            or config['weight_profile'] != audit or config['question_ids'] != row['question_ids']):
        raise ValueError('CWR manifest differs from the frozen grading conditions')
    compiled = runner.compile_bundle(modules, bundle, task_contract=contract)
    if sha(runner._json_bytes(compiled)) != config['compiled_bundle_sha256']:
        raise ValueError('Compiled bundle differs')
    read(cwr / 'codex-model-catalog.json', plan['catalog_sha256'])
    read(cwr / 'responses/schemas/batch-0001.json', row['cwr_schema_sha256'])
    checkpoint_raw = read(cwr / 'responses/batch-0001.json', None if seal is None else digest(seal['checkpoint_sha256']))
    checkpoint = decode(checkpoint_raw)
    if (checkpoint.get('format_version') != 5 or checkpoint['accepted_attempt'] != 1
            or checkpoint['effective_prompt_sha256'] != row['cwr_prompt_sha256']
            or checkpoint['base_prompt_sha256'] != row['cwr_prompt_sha256']
            or checkpoint['question_ids'] != row['question_ids'] or 'recovered_from_rejected' in checkpoint):
        raise ValueError('Checkpoint is not the accepted frozen first attempt')
    settled_path = cwr / 'responses/attempt-lifecycle/batch-0001/attempt-0001.settled.json'
    settled_raw = read(settled_path, None if seal is None else digest(seal['settled_sha256']))
    settled = decode(settled_raw)
    if (settled['outcome'] != 'accepted' or settled['evidence'] !=
            {'kind': 'accepted_checkpoint', 'path': 'responses/batch-0001.json', 'sha256': sha(checkpoint_raw)}):
        raise ValueError('Attempt settlement does not bind this checkpoint')
    verdicts, batches, checkpoint_sha = runner._load_checkpoints(
        cwr, artifact_text=runner._read_text_record(story)['text'],
        context_texts=[runner._read_text_record(context)['text']], batch_attempts=1,
        codex_receipt_policy=v8.POLICY, codex_model=plan['model'], codex_reasoning=plan['reasoning'])
    if batches != 1 or checkpoint_sha != sha(checkpoint_raw) or [v['question_id'] for v in verdicts] != row['question_ids']:
        raise ValueError('Replayed verdict bank differs')
    runner._validate_or_reconstruct_attempt_lifecycle(
        output_dir=cwr, config_sha256=config_sha, batch_attempts=1,
        reconstruct=False, strict_v5=True, require_durable=True)
    base['verify_instruction'](cwr, checkpoint['provider'], plan['instruction_sha256'])
    verdict_raw = read(cwr / 'verdicts.jsonl', None if seal is None else digest(seal['verdicts_sha256']))
    if verdict_raw != runner._verdicts_bytes(verdicts):
        raise ValueError('Saved verdicts disagree with checkpoint replay')
    score_raw = read(cwr / 'score.json', None if seal is None else digest(seal['score_sha256']))
    score = decode(score_raw)
    derived = runner.score_bundle(modules, bundle, verdicts, artifact_id=row['artifact_id'], task_contract=contract)
    derived['weight_profile'] = audit
    if score != derived or (seal is not None and score['status'] != seal['status']):
        raise ValueError('Saved canonical score disagrees with scorer replay')
    canonical, projection = base['confidence_projection'](score, verdicts, row['question_ids'])
    return {'canonical': canonical, 'confidence_projection': projection, 'coverage': score['coverage'],
            'cwr_checkpoint_sha256': checkpoint_sha, 'cwr_settled_sha256': sha(settled_raw),
            'score_sha256': sha(score_raw), 'verdicts_sha256': sha(verdict_raw)}, checkpoint['provider']['reported']['session_id']


def replay_direct(case, row, plan, base, launcher, replay, seal):
    read, load, decode = (base[name] for name in ('read', 'load', 'decode'))
    v8 = replay[1]
    direct = case / 'direct'
    read(direct / 'codex-model-catalog.json', plan['catalog_sha256'])
    read(direct / 'schema.json', plan['direct_schema_sha256'])
    if load(direct / 'started.json') != {'attempt': 1, 'prompt_sha256': row['direct_prompt_sha256']}:
        raise ValueError('Direct start differs from the authorized first attempt')
    prompt = read(launcher['PLAN'] / f"case-{row['ordinal']:03d}/direct-prompt.txt", row['direct_prompt_sha256']).decode('utf-8')
    provider_raw = read(direct / 'provider.json', digest(seal['provider_sha256']))
    provider = decode(provider_raw)
    final = base['verified_artifact'](direct, provider['provider_artifacts']['codex_message'])
    if sha(final) != digest(seal['response_sha256']):
        raise ValueError('Direct final differs from completion seal')
    v8.verify(direct, provider, prompt=prompt, model=plan['model'], reasoning=plan['reasoning'], final_raw=final)
    base['verify_instruction'](direct, provider, plan['instruction_sha256'])
    parsed = decode(final)
    if not isinstance(parsed, dict) or set(parsed) != {'coherence'}:
        raise ValueError('Direct score field differs')
    value = parsed['coherence']
    if value is not None and (type(value) is not int or not 1 <= value <= 5):
        raise ValueError('Direct score outside 1–5')
    return {'direct': value, 'direct_provider_sha256': sha(provider_raw),
            'direct_response_sha256': sha(final)}, provider['reported']['session_id']


def identity(row, state, allocated):
    return {**{k: row[k] for k in ('ordinal', 'population', 'context_ordinal', 'case_id',
                                    'condition_sha256', 'story_sha256', 'words')},
            'state': state, 'cwr_allocated': allocated >= 1, 'direct_allocated': allocated == 2}


def freeze(join_sha):
    base, launcher, plan = load_study()
    started, terminal, join = verify_join(join_sha, base, launcher)
    pins = allocation_chain(started, terminal, plan, base, launcher)
    replay = load_replay(base, launcher, plan)
    rows, sessions = [], set()
    count = terminal['completed']

    def remember(native_id):
        if not isinstance(native_id, str) or not native_id or native_id in sessions:
            raise ValueError('Missing or repeated native session identity')
        sessions.add(native_id)

    for n, row in enumerate(plan['cases'], 1):
        case = launcher['OUTPUT'] / f'case-{n:03d}'
        held = join['terminal_name'] == 'held.json' and n == count + 1
        allocated = max(0, min(2, len(pins) - 2*(n-1)))
        entry = {**identity(row, 'completed' if n <= count else 'held' if held else 'unreached', allocated),
                 'canonical': None, 'confidence_projection': None, 'direct': None, 'coverage': None}
        if n <= count:
            raw = base['read'](case / 'completed.json')
            seal = base['decode'](raw)
            if seal['case'] != n or seal['last_position'] != pins[2*n-1]:
                raise ValueError('Completion seal does not bind the direct allocation')
            for func, name in ((replay_cwr, 'cwr'), (replay_direct, 'direct')):
                data, native_id = func(case, row, plan, base, launcher, replay, seal[name])
                remember(native_id)
                entry.update(data)
            entry['completion_sha256'] = sha(raw)
        elif held and allocated:
            # A durable accepted CWR score may survive a later failed direct arm.
            # A direct result with no completed seal stays unadmitted.
            cwr = case / 'cwr'
            if all((cwr / name).is_file() for name in (
                    'score.json', 'verdicts.jsonl', 'responses/batch-0001.json',
                    'responses/attempt-lifecycle/batch-0001/attempt-0001.settled.json')):
                data, native_id = replay_cwr(case, row, plan, base, launcher, replay, None)
                remember(native_id)
                entry.update(data)
        rows.append(entry)
    return {**provenance(join_sha, started, terminal, join, pins),
            'native_receipts_replayed': len(sessions),
            'join_evidence': 'Controller-saved original tool result; not independent backend authentication.',
            'cases': rows}


def provenance(join_sha, started, terminal, join, pins):
    return {'policy': POLICY, 'plan_sha256': PLAN_SHA, 'protocol_sha256': PROTOCOL_SHA,
            'selection_sha256': SELECTION_SHA, 'join_sha256': join_sha, 'original_session': SESSION,
            'freezer_sha256': sha(Path(__file__).read_bytes()), 'launcher_sha256': LAUNCHER_SHA,
            'started_sha256': join['started_sha256'], 'terminal_name': join['terminal_name'],
            'terminal_sha256': join['terminal_sha256'],
            'instruction_binding_sha256': started['instruction_binding_sha256'],
            'planned': N_CASES, 'completed': terminal['completed'],
            'allocations_verified': len(pins), 'references_opened_by_freezer': False}


def load_freeze(freeze_sha256):
    """Read a caller-pinned actual freeze and check its original joined evidence before using it."""
    base, launcher, plan = load_study()
    frozen = base['load'](ROOT / FREEZE_NAME, digest(freeze_sha256))
    join_sha = digest(frozen.get('join_sha256'))
    started, terminal, join = verify_join(join_sha, base, launcher)
    pins = allocation_chain(started, terminal, plan, base, launcher)
    if (any(frozen.get(k) != v for k, v in provenance(join_sha, started, terminal, join, pins).items())
            or frozen.get('references_opened_by_freezer') is not False):
        raise ValueError('Frozen provenance differs from the actual joined evidence')
    count = terminal['completed']
    replayed = 0
    for n, (entry, row) in enumerate(zip(frozen['cases'], plan['cases'], strict=True), 1):
        held = n == count + 1 and join['terminal_name'] == 'held.json'
        state = 'completed' if n <= count else 'held' if held else 'unreached'
        allocated = max(0, min(2, len(pins) - 2*(n-1)))
        if any(entry.get(k) != v for k, v in identity(row, state, allocated).items()):
            raise ValueError('Frozen case identity or disposition differs')
        canonical, projection, direct = (entry[k] for k in ('canonical', 'confidence_projection', 'direct'))
        if ((canonical is not None and (type(canonical) not in (int, float) or not 0 <= canonical <= 100))
                or (projection is not None and (not isinstance(projection, str) or not 0 <= Fraction(projection) <= 1))
                or (direct is not None and (type(direct) is not int or not 1 <= direct <= 5))):
            raise ValueError('Frozen prediction outside planned scale')
        if state != 'completed' and direct is not None:
            raise ValueError('Unsealed case contains a direct score')
        replayed += 2 if state == 'completed' else int('cwr_checkpoint_sha256' in entry)
        if state != 'completed' and 'cwr_checkpoint_sha256' in entry:
            if not held or not allocated:
                raise ValueError('Unexpected single-arm evidence')
        elif state != 'completed' and any(entry[k] is not None for k in ('canonical', 'confidence_projection', 'coverage')):
            raise ValueError('Unverified partial CWR score')
    if frozen.get('native_receipts_replayed') != replayed:
        raise ValueError('Frozen receipt count differs')
    return frozen


def main():
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original-session', type=int, choices=(SESSION,), required=True)
    parser.add_argument('--join-sha256', required=True)
    args = parser.parse_args()
    result = freeze(args.join_sha256)
    base = pinned_source(VIS / 'idest-holdout-20261214/freeze_holdout.py', IDEST_FREEZER_SHA)
    print(json.dumps({'freeze_sha256': base['save'](ROOT / FREEZE_NAME, result),
                      'completed': result['completed'], 'native_receipts': result['native_receipts_replayed']}))


if __name__ == '__main__':
    main()
