import json
import pytest
from hbqrs import codex_receipts_v5 as v5, codex_receipts_v6 as v6
from hbqrs.core import HBQError
from test_runner import _native_run
from test_runner_v4_receipts import alias_process
from test_runner_v5_receipts import catalog


def run(tmp_path, path, **kwargs):
    return _native_run(tmp_path, codex_receipt_policy=v6.POLICY,
                       codex_model_catalog_path=path, **kwargs)


def test_v6_goals_disabled_capture_replay_and_no_v5_resume_upgrade(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)  # Invented catalog hash, test process only.
    calls = alias_process(monkeypatch, tmp_path / 'home')
    assert run(tmp_path, path)['verdicts'] == 1
    argv, = calls
    index = argv.index('goals')
    assert argv[index - 1] == '--disable'
    assert 'goals' not in v5.LAUNCH_ARGUMENTS
    config = json.loads((tmp_path / 'run/run.json').read_bytes())['configuration']['codex_receipt']
    assert config['launch_policy']['goals'] is False
    assert config['v5_binding'] == v5.binding()
    assert run(tmp_path, path, resume=True)['verdicts'] == 1
    with pytest.raises(HBQError, match='provider settings changed'):
        _native_run(tmp_path, resume=True, codex_receipt_policy=v5.POLICY, codex_model_catalog_path=path)
    assert len(calls) == 1


def test_v6_malformed_receipt_retained_without_resend(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = alias_process(monkeypatch, tmp_path / 'home', malformed=True)
    with pytest.raises(HBQError, match='not retryable'): run(tmp_path, path)
    assert list((tmp_path / 'run/responses').glob('*.rollout.jsonl'))
    with pytest.raises(HBQError, match='terminal nonretryable'): run(tmp_path, path, resume=True)
    assert len(calls) == 1



def test_existing_v5_run_cannot_upgrade_to_v6(tmp_path, monkeypatch):
    path = catalog(tmp_path, monkeypatch)
    calls = alias_process(monkeypatch, tmp_path / 'home')
    assert _native_run(tmp_path, codex_receipt_policy=v5.POLICY,
                       codex_model_catalog_path=path)['verdicts'] == 1
    assert 'goals' not in calls[0]
    with pytest.raises(HBQError, match='provider settings changed'):
        run(tmp_path, path, resume=True)
    assert len(calls) == 1
