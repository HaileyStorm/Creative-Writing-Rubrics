import json
from pathlib import Path

import pytest

from hbqrs import codex_receipts_v5 as v5, runner
from hbqrs.core import HBQError
from test_runner import _native_run
from test_runner_v4_receipts import alias_process


def catalog(tmp_path, monkeypatch):
    # Invented catalog fixture; production admits only its qualified exact SHA.
    raw = b'{"models":[{"slug":"gpt-6.1-sol"}]}\n'
    monkeypatch.setattr(v5, 'CATALOG_SHA256', v5.v1.sha(raw))
    monkeypatch.setitem(v5.LAUNCH_POLICY, 'catalog_sha256', v5.v1.sha(raw))
    path = tmp_path / 'source-catalog.json'
    path.write_bytes(raw)
    return path


def run(tmp_path, path, **kwargs):
    return _native_run(tmp_path, codex_receipt_policy=v5.POLICY,
                       codex_model_catalog_path=path, **kwargs)


def test_catalog_frozen_launch_and_resume(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = alias_process(monkeypatch, tmp_path / 'home')
    assert run(tmp_path, path)['verdicts'] == 1
    argv, = calls
    frozen = tmp_path / 'run' / v5.CATALOG_FILE
    assert frozen.read_bytes() == path.read_bytes()
    assert 'model_catalog_json=' + json.dumps(str(frozen.resolve())) in argv
    assert 'sleep_tool' in argv and 'current_time_reminder' in argv
    assert 'tools.experimental_request_user_input.enabled=false' in argv
    assert 'features.multi_agent_v2={enabled=false,disable_native_tools=true}' in argv
    config = json.loads((tmp_path / 'run/run.json').read_bytes())['configuration']['codex_receipt']
    assert config['model_catalog']['sha256'] == v5.CATALOG_SHA256
    assert run(tmp_path, path, resume=True)['verdicts'] == 1
    frozen.write_bytes(b'{}')
    with pytest.raises(HBQError, match='catalog differs'): run(tmp_path, path, resume=True)
    assert len(calls) == 1


def test_catalog_source_drift_and_path_change_rejected_before_dispatch(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = alias_process(monkeypatch, tmp_path / 'home')
    assert run(tmp_path, path)['verdicts'] == 1
    other = tmp_path / 'other.json'; other.write_bytes(path.read_bytes())
    with pytest.raises(HBQError, match='provider settings changed'): run(tmp_path, other, resume=True)
    path.write_bytes(b'{}')
    with pytest.raises(HBQError, match='Invalid tools-off catalog'): run(tmp_path, path, resume=True)
    assert len(calls) == 1


def test_missing_catalog_not_recreated_on_resume(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = alias_process(monkeypatch, tmp_path / 'home')
    assert run(tmp_path, path)['verdicts'] == 1
    frozen = tmp_path / 'run' / v5.CATALOG_FILE
    frozen.unlink()
    with pytest.raises(HBQError, match='catalog differs'): run(tmp_path, path, resume=True)
    assert not frozen.exists() and len(calls) == 1


def test_rejected_receipt_retains_evidence_and_no_resend(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = alias_process(monkeypatch, tmp_path / 'home', malformed=True)
    with pytest.raises(HBQError, match='not retryable'): run(tmp_path, path)
    assert list((tmp_path / 'run/responses').glob('*.rollout.jsonl'))
    with pytest.raises(HBQError, match='terminal nonretryable'): run(tmp_path, path, resume=True)
    assert len(calls) == 1


def test_catalog_change_in_admission_hook_stops_launch(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = alias_process(monkeypatch, tmp_path / 'home')
    def corrupt(_): (tmp_path / 'run' / v5.CATALOG_FILE).write_bytes(b'{}')
    with pytest.raises(HBQError): run(tmp_path, path, before_provider_attempt=corrupt)
    assert len(calls) == 0
    with pytest.raises(HBQError): run(tmp_path, path, resume=True)
    assert len(calls) == 0



def test_catalog_change_after_codex_launch_callback_stops_subprocess(tmp_path, monkeypatch):
    source = catalog(tmp_path, monkeypatch)
    output = tmp_path / 'direct'
    output.mkdir()
    frozen = output / v5.CATALOG_FILE
    frozen.write_bytes(source.read_bytes())
    schema = output / 'schema.json'; schema.write_text('{}')
    monkeypatch.setenv('CODEX_HOME', str(tmp_path / 'home'))
    calls = []
    def unexpected(*args, **kwargs):
        calls.append(args)
        raise AssertionError('Catalog drift must stop before subprocess')
    monkeypatch.setattr(runner.subprocess, 'run', unexpected)
    with pytest.raises(HBQError, match='catalog differs before dispatch'):
        runner._call_codex(executable='fixture', model='gpt-6.1-sol', reasoning='high',
            prompt='fixture', output_dir=output, response_schema=schema, batch_number=1,
            timeout=1, codex_receipt_policy=v5.POLICY,
            before_provider_attempt=lambda: frozen.write_bytes(b'{}'))
    assert not calls
    assert not list((output / 'responses').glob('*.events.jsonl'))



def test_existing_openai_path_needs_no_codex_catalog(monkeypatch):
    from io import BytesIO
    observed = []
    class Opener:
        def open(self, request, timeout):
            observed.append(json.loads(request.data))
            return BytesIO(json.dumps({'model': 'fixture-model', 'choices': [
                {'message': {'role': 'assistant', 'content': '{}'}}]}).encode())
    monkeypatch.delenv('HBQ_TEST_UNUSED_API_KEY', raising=False)
    monkeypatch.setattr(runner, 'build_opener', lambda *handlers: Opener())
    callbacks = []
    content, record = runner._call_openai(endpoint='https://example.invalid/v1/chat/completions',
        api_key_env='HBQ_TEST_UNUSED_API_KEY', model='fixture-model', system_prompt='fixture',
        user_prompt='fixture', temperature=None, allow_model_mismatch=False, timeout=1,
        before_provider_attempt=lambda: callbacks.append('before'))
    assert content == '{}' and record['model'] == 'fixture-model'
    assert callbacks == ['before'] and len(observed) == 1
