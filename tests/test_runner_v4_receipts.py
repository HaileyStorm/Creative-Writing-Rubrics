import json

import pytest

from hbqrs import codex_receipts_v3 as v3, codex_receipts_v4 as v4, runner
from hbqrs.core import HBQError
from test_runner import _native_codex_process, _native_run


def alias_process(monkeypatch, home, *, malformed=False):
    calls = _native_codex_process(monkeypatch, home)
    original = runner.subprocess.run
    def completed(*args, **kwargs):
        result = original(*args, **kwargs)
        path, = home.rglob('rollout-*.jsonl')
        rows = [json.loads(line) for line in path.read_bytes().splitlines()]
        rows[0]['payload']['model_provider'] = v4.PROVIDER_ID
        rows[5]['payload']['model_provider'] = v4.PROVIDER_ID
        if malformed: rows.insert(8, {'type': 'event_msg', 'payload': {'type': 'item_started'}})
        path.write_bytes(b''.join(json.dumps(row).encode() + b'\n' for row in rows))
        return result
    monkeypatch.setattr(runner.subprocess, 'run', completed)
    return calls


def test_named_provider_launch_capture_resume_and_policy_change(tmp_path, monkeypatch):
    calls = alias_process(monkeypatch, tmp_path / 'home')
    assert _native_run(tmp_path, codex_receipt_policy=v4.POLICY)['verdicts'] == 1
    argv, = calls
    assert 'forced_login_method="chatgpt"' in argv
    assert 'model_provider="cwr_no_retry"' in argv
    provider_toml, = [x for x in argv if x.startswith('model_providers.')]
    assert 'request_max_retries=0' in provider_toml and 'stream_max_retries=0' in provider_toml
    assert 'supports_websockets=false' in provider_toml and 'requires_openai_auth=true' in provider_toml
    assert 'base_url' not in provider_toml and 'env_key' not in provider_toml
    config = json.loads((tmp_path / 'run/run.json').read_bytes())['configuration']['codex_receipt']
    assert config['launch_policy'] == v4.LAUNCH_POLICY
    assert _native_run(tmp_path, resume=True, codex_receipt_policy=v4.POLICY)['verdicts'] == 1
    with pytest.raises(HBQError, match='provider settings changed'):
        _native_run(tmp_path, resume=True, codex_receipt_policy=v3.POLICY)
    assert len(calls) == 1


def test_named_provider_rejected_receipt_is_retained_without_resend(tmp_path, monkeypatch):
    calls = alias_process(monkeypatch, tmp_path / 'home', malformed=True)
    with pytest.raises(HBQError, match='not retryable'):
        _native_run(tmp_path, codex_receipt_policy=v4.POLICY)
    assert list((tmp_path / 'run/responses').glob('*.rollout.jsonl'))
    with pytest.raises(HBQError, match='terminal nonretryable'):
        _native_run(tmp_path, resume=True, codex_receipt_policy=v4.POLICY)
    assert len(calls) == 1
