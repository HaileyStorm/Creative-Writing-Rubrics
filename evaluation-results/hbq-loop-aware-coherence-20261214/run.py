"""Run the frozen repetition-aware development condition on the shared serial lane."""
import argparse
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import re
import runpy
import sys

ROOT = Path(__file__).resolve().parent
VIS = ROOT.parent
SOURCE = VIS / 'nextchapter-coherence-20261214'
SOURCE_RUNNER_SHA = '83ed16ef3b61c418e437fe32faa9a3fd2cf8fbe2b104e5ed0852ec88f9cac55c'
PLAN_SHA = 'c0e9f6bf38da55d61b30a9ec94a36f1c7ad61afc34f88c4a18eb3ffc0cc10cb0'
TAIL_HELPER_SHA = '88e4a62269208a5f3d8b39b5ad7684af4b9dab83e8a100afff442a48d9f45faf'
OUTPUT = ROOT / 'live-loop-judge-v1'
TAG = 'chapter-loop-judge-dev-v1'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def checked(path, expected):
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError('Changed source: ' + path.name)
    return data

def load_source():
    path = SOURCE / 'run_chapter_v1.py'
    checked(path, SOURCE_RUNNER_SHA)
    return runpy.run_path(str(path))

def check_inputs():
    data = checked(ROOT / 'prepared-private-v1/plan.json', PLAN_SHA)
    plan = json.loads(data)
    prepared = ROOT / 'prepared-private-v1'
    if (plan['policy'] != 'chapter_loop_judge_development_v1' or plan['planned_calls'] != 32
            or len(plan['cases']) != 32 or plan['provider_contact'] is not False
            or plan['model'] != 'gpt-6.1-sol' or plan['reasoning'] != 'high'):
        raise ValueError('Unexpected study plan')
    checked(ROOT / 'PROTOCOL.md', plan['protocol_sha256'])
    checked(ROOT / 'prepare.py', plan['preparer_sha256'])
    instructions = checked(prepared / 'instructions.txt', plan['instruction_sha256']).decode('utf8')
    schema = checked(prepared / 'schema.json', plan['schema_sha256'])
    prompts = set()
    for n, row in enumerate(plan['cases'], 1):
        if row['ordinal'] != n:
            raise ValueError('Unexpected selected order')
        story = checked(SOURCE / 'inputs-private-v1' / row['story_path'], row['story_sha256']).decode('utf8')
        condition = checked(SOURCE / 'inputs-private-v1' / row['condition_path'], row['condition_sha256']).decode('utf8')
        data = json.dumps({'title_or_condition': condition, 'story': story}, ensure_ascii=False, separators=(',', ':'))
        prompt = checked(prepared / f'prompt-{n:03d}.txt', row['prompt_sha256'])
        if prompt != (instructions + data + '\n').encode('utf8') or row['prompt_sha256'] == row['baseline_direct_prompt_sha256']:
            raise ValueError('Prompt does not match the new frozen condition')
        prompts.add(row['prompt_sha256'])
    if len(prompts) != 32:
        raise ValueError('Repeated new prompt')
    return plan, schema

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--preflight', action='store_true')
    mode.add_argument('--dispatch', action='store_true')
    parser.add_argument('--prior-position', type=Path)
    parser.add_argument('--prior-sha256')
    parser.add_argument('--first-position', type=int)
    args = parser.parse_args()
    old = load_source()
    plan, schema = check_inputs()
    runner, _, receipt, binding, identity = old['bind_runtime']()
    if args.check:
        print(json.dumps({'status': 'inputs_match', 'planned': 32, 'provider_contact': False}))
        return 0
    if not (args.prior_position and args.prior_sha256 and args.first_position):
        raise ValueError('Previous retained position required')
    with old['MUTEX'].open('r+b') as lock:
        lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            prior = args.prior_position.resolve(strict=True)
            if not prior.is_relative_to(VIS.resolve()):
                raise ValueError('Previous position outside work root')
            previous = json.loads(checked(prior, args.prior_sha256))
            if (type(previous.get('position')) is not int or args.first_position != previous['position'] + 1
                    or previous.get('old_positions_released') is not False):
                raise ValueError('Previous position differs')
            helper = VIS / 'scope-clarification-20261212/run_scope_comparison_v1.py'
            checked(helper, TAIL_HELPER_SHA)
            runpy.run_path(str(helper))['require_current_tail'](prior, args.prior_sha256, previous['position'])
            old['check_stops']()
            if os.path.lexists(ROOT / 'STOP') or os.path.lexists(OUTPUT) or any(ROOT.glob(f'capacity*-{TAG}.json')):
                raise ValueError('Existing stop or evidence; reconcile before running')
            prompts = {row['prompt_sha256'] for row in plan['cases']}
            for directory in VIS.iterdir():
                if not directory.is_dir() or 'fixture' in directory.name.lower():
                    continue
                for path in directory.glob('capacity*.json'):
                    if re.fullmatch(r'capacity\d+-.*\.json', path.name) is None:
                        continue
                    record = json.loads(path.read_bytes(), object_pairs_hook=old['unique'], parse_constant=old['bad_constant'])
                    if record.get('prompt_sha256') in prompts or record.get('plan_sha256') == PLAN_SHA:
                        raise ValueError('Retained attempt already matches this condition')
            old['check_native_cwd'](ROOT)
            if args.preflight:
                print(json.dumps({'status': 'eligible_preflight', 'planned': 32, 'provider_contact': False}))
                return 0
            OUTPUT.mkdir(exist_ok=False)
            save = old['save']
            save(OUTPUT / 'started.json', {'plan_sha256': PLAN_SHA, 'launcher_sha256': sha(Path(__file__).read_bytes()),
                 'prior_path': str(prior), 'prior_sha256': args.prior_sha256, 'first_position': args.first_position,
                 'instruction_binding_sha256': binding['wrapped_sha256'], 'automatic_resend': False})
            state = {'last_sha': args.prior_sha256, 'next': args.first_position, 'latest': None, 'attempted': None, 'completed': 0}
            seen = set(); current = None
            try:
                for row in plan['cases']:
                    current = row['ordinal']
                    case = OUTPUT / f'case-{current:03d}'
                    case.mkdir()
                    (case / 'schema.json').write_bytes(schema)
                    (case / 'codex-model-catalog.json').write_bytes(checked(old['CATALOG'], old['CATALOG_SHA']))
                    prompt = checked(ROOT / 'prepared-private-v1' / f'prompt-{current:03d}.txt', row['prompt_sha256']).decode('utf8')
                    old['check_native_cwd'](case)
                    def before_attempt():
                        old['check_stops']()
                        if os.path.lexists(ROOT / 'STOP'):
                            raise ValueError('Study stopped')
                        if old['exe_identity']() != identity or receipt.instruction_source_binding(old['HOME']) != binding:
                            raise ValueError('Native executable or instructions changed')
                        checked(case / 'schema.json', plan['schema_sha256'])
                        if state['next'] != args.first_position + current - 1:
                            raise ValueError('Unexpected allocation order')
                        position = state['next']
                        path = ROOT / f'capacity{position}-{TAG}.json'
                        state['attempted'] = {'position': position, 'path': str(path), 'case': current}
                        saved = save(path, {'position': position, 'limit': position, 'retained_prior_positions': position - 1,
                            'prior_sha256': state['last_sha'], 'plan_sha256': PLAN_SHA, 'case': current, 'arm': 'loop_aware_direct',
                            'batch': 1, 'prompt_sha256': row['prompt_sha256'], 'schema_sha256': plan['schema_sha256'],
                            'serial': True, 'automatic_resend': False, 'old_positions_released': False})
                        state['last_sha'] = saved; state['next'] += 1
                        state['latest'] = {'position': position, 'path': str(path), 'sha256': saved}; state['attempted'] = None
                        save(case / 'started.json', {'attempt': 1, 'prompt_sha256': row['prompt_sha256']})
                    content, provider = runner._call_codex(model=old['MODEL'], reasoning=old['EFFORT'], prompt=prompt,
                        output_dir=case, response_schema=case / 'schema.json', batch_number=1, attempt_number=1,
                        timeout=600, codex_receipt_policy=receipt.POLICY, codex_instruction_binding=binding,
                        before_provider_attempt=before_attempt, executable=str(old['EXE']))
                    if state['next'] != args.first_position + current:
                        raise ValueError('Missing attempt allocation')
                    save(case / 'provider.json', provider)
                    artifact = provider['provider_artifacts']['codex_message']
                    message = (case / artifact['path']).resolve(strict=True)
                    if not message.is_relative_to(case.resolve()):
                        raise ValueError('Response escapes output')
                    raw = checked(message, artifact['sha256'])
                    if len(raw) != artifact['bytes'] or raw.decode('utf8') != content:
                        raise ValueError('Response bytes differ')
                    receipt.verify(case, provider, prompt=prompt, model=old['MODEL'], reasoning=old['EFFORT'], final_raw=raw)
                    parsed = json.loads(raw, object_pairs_hook=old['unique'], parse_constant=old['bad_constant'])
                    if (not isinstance(parsed, dict) or set(parsed) != {'coherence', 'recurrence', 'reason'}
                            or not (parsed['coherence'] is None or type(parsed['coherence']) is int and 1 <= parsed['coherence'] <= 5)
                            or parsed['recurrence'] not in ('none', 'functional', 'unproductive_loop', 'unclear')
                            or not isinstance(parsed['reason'], str) or not 1 <= len(parsed['reason']) <= 1500):
                        raise ValueError('Invalid response')
                    native_id = provider['reported']['session_id']
                    if not isinstance(native_id, str) or not native_id or native_id in seen:
                        raise ValueError('Native session missing or repeated')
                    seen.add(native_id)
                    save(case / 'completed.json', {'case': current, 'response_sha256': sha(raw),
                        'provider_sha256': sha((case / 'provider.json').read_bytes()), 'last_position': state['latest']})
                    state['completed'] += 1
            except BaseException as exc:
                held = {'case': current, 'completed': state['completed'], 'error_class': type(exc).__name__,
                        'latest_allocated_position': state['latest'], 'position_attempted': state['attempted'],
                        'automatic_resend': False, 'old_positions_released': False}
                try:
                    provider = getattr(exc, 'provider_record', None)
                    if provider is not None:
                        held['failure_provider_sha256'] = save(OUTPUT / 'failure-provider.json', provider)
                    content = getattr(exc, 'content', None)
                    if isinstance(content, str):
                        data = content.encode('utf8')
                        with (OUTPUT / 'failure-content.original.txt').open('xb') as stream:
                            stream.write(data); stream.flush(); os.fsync(stream.fileno())
                        held['failure_content_sha256'] = sha(data)
                except (OSError, TypeError, ValueError) as error:
                    held['failure_evidence_save_error'] = type(error).__name__
                save(OUTPUT / 'held.json', held)
                raise
            save(OUTPUT / 'terminal.json', {'status': 'completed', 'completed': state['completed'],
                 'latest_allocated_position': state['latest'], 'automatic_resend': False, 'old_positions_released': False})
            print(json.dumps({'status': 'completed', 'cases': state['completed']}))
            return 0
        finally:
            lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)

if __name__ == '__main__':
    sys.exit(main())
