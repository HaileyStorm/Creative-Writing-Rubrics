import pytest
from hbqrs import codex_receipts_v4 as v4, codex_receipts_v5 as v5
from test_codex_receipts import raw
from test_codex_receipts_v4 import alias_fixture


def project(reader, cwd, rollout, events, final):
    return reader.project(raw(rollout), raw(events), final, prompt='Judge this synthetic passage.',
                          model='gpt-6.1-sol', reasoning='high', cwd=cwd)


def test_exact_configuration_update_preserves_original_bytes(tmp_path):
    rollout, events, final = alias_fixture(tmp_path)
    rollout.insert(6, {'type': 'response_item', 'payload': {
        'type': 'configuration_update', 'reasoning': {'effort': 'high'}}})
    result = project(v5, tmp_path, rollout, events, final)
    assert result['rollout_sha256'] == v5.v1.sha(raw(rollout))
    assert result['reported']['provider'] == 'cwr_no_retry'
    with pytest.raises(ValueError): project(v4, tmp_path, rollout, events, final)


@pytest.mark.parametrize('payload', [
    {'type': 'configuration_update', 'reasoning': {'effort': 'low'}},
    {'type': 'configuration_update', 'reasoning': {'effort': 'high'}, 'other': None},
    {'type': 'configuration_update', 'reasoning': {'effort': 'high'}, 'additional_tools': []},
    {'type': 'function_call', 'name': 'clock'},
])
def test_unknown_config_and_tool_surfaces_rejected(tmp_path, payload):
    rollout, events, final = alias_fixture(tmp_path)
    rollout.insert(6, {'type': 'response_item', 'payload': payload})
    with pytest.raises(ValueError): project(v5, tmp_path, rollout, events, final)


def test_repeated_config_update_rejected(tmp_path):
    rollout, events, final = alias_fixture(tmp_path)
    update = {'type': 'response_item', 'payload': {'type': 'configuration_update', 'reasoning': {'effort': 'high'}}}
    rollout[6:6] = [update, update]
    with pytest.raises(ValueError): project(v5, tmp_path, rollout, events, final)



def test_catalog_rejection_retains_readable_original_rollout(tmp_path):
    from datetime import datetime, timezone
    rollout, events, final = alias_fixture(tmp_path)
    responses = tmp_path / 'responses'; responses.mkdir()
    event_path = responses / 'events.jsonl'; event_path.write_bytes(raw(events))
    message_path = responses / 'message.json'; message_path.write_bytes(final)
    original = tmp_path / 'original.jsonl'; original.write_bytes(raw(rollout))
    (tmp_path / v5.CATALOG_FILE).write_bytes(b'{}')
    with pytest.raises(ValueError, match='catalog bytes differ'):
        v5.capture(tmp_path, 'attempt', events_path=event_path, message_path=message_path,
            prompt='Judge this synthetic passage.', model='gpt-6.1-sol', reasoning='high',
            codex_home=tmp_path, started_at=datetime.now(timezone.utc), rollout_path=original)
    assert (responses / 'attempt.rollout.jsonl').read_bytes() == original.read_bytes()
    assert not (responses / 'attempt.receipt.json').exists()
