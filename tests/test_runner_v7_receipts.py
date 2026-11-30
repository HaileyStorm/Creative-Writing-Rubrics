import json
import pytest
from hbqrs import codex_receipts_v6 as v6, codex_receipts_v7 as v7, runner
from hbqrs.core import HBQError
from test_runner import _native_run
from test_runner_v4_receipts import alias_process
from test_runner_v5_receipts import catalog
from test_codex_receipts_v7 import qualify_instructions, extra_message


def augmented_process(monkeypatch, home, *, malformed=False):
    wrapped = qualify_instructions(monkeypatch, home)
    calls = alias_process(monkeypatch, home, malformed=malformed)
    original = runner.subprocess.run
    def completed(*args, **kwargs):
        result = original(*args, **kwargs)
        path, = home.rglob('rollout-*.jsonl')
        rows = [json.loads(line) for line in path.read_bytes().splitlines()]
        rows.insert(4, extra_message(wrapped))
        path.write_bytes(b''.join(json.dumps(row).encode() + b'\n' for row in rows))
        return result
    monkeypatch.setattr(runner.subprocess, 'run', completed)
    return calls


def run(tmp_path, path, **kwargs):
    return _native_run(tmp_path, codex_receipt_policy=v7.POLICY,
                       codex_model_catalog_path=path, **kwargs)


def test_augmented_runner_capture_replay_and_older_policy_mismatch(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = augmented_process(monkeypatch, tmp_path / 'home')
    assert run(tmp_path, path)['verdicts'] == 1
    config = json.loads((tmp_path / 'run/run.json').read_bytes())['configuration']['codex_receipt']
    assert config['global_instructions']['source_sha256'] == v7.SOURCE_SHA256
    assert config['launch_policy']['input_condition'] == v7.INPUT_CONDITION
    assert 'goals' in calls[0] and 'sleep_tool' in calls[0]
    assert run(tmp_path, path, resume=True)['verdicts'] == 1
    with pytest.raises(HBQError, match='provider settings changed'):
        _native_run(tmp_path, resume=True, codex_receipt_policy=v6.POLICY, codex_model_catalog_path=path)
    assert len(calls) == 1


def test_v6_cannot_upgrade_and_replay_as_augmented_v7(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    home = tmp_path / 'home'; qualify_instructions(monkeypatch, home)
    calls = alias_process(monkeypatch, home)
    assert _native_run(tmp_path, codex_receipt_policy=v6.POLICY, codex_model_catalog_path=path)['verdicts'] == 1
    with pytest.raises(HBQError, match='provider settings changed'): run(tmp_path, path, resume=True)
    assert len(calls) == 1


def test_global_instruction_change_in_admission_hook_stops_before_launch(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    home = tmp_path / 'home'; calls = augmented_process(monkeypatch, home)
    def corrupt(_): (home / 'AGENTS.md').write_bytes(b'changed')
    with pytest.raises(HBQError): run(tmp_path, path, before_provider_attempt=corrupt)
    assert len(calls) == 0


def test_rejected_augmented_receipt_retained_and_never_resent(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = augmented_process(monkeypatch, tmp_path / 'home', malformed=True)
    with pytest.raises(HBQError, match='not retryable'): run(tmp_path, path)
    assert list((tmp_path / 'run/responses').glob('*.rollout.jsonl'))
    with pytest.raises(HBQError, match='terminal nonretryable'): run(tmp_path, path, resume=True)
    assert len(calls) == 1
