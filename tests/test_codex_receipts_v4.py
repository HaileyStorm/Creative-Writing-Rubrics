from datetime import datetime, timezone
import json

import pytest

from hbqrs import codex_receipts_v4 as v4
from test_codex_receipts import native_fixture, raw


def alias_fixture(cwd):
    rollout, events, final = native_fixture(cwd)
    rollout[0]['payload']['model_provider'] = v4.PROVIDER_ID
    rollout[5]['payload']['model_provider'] = v4.PROVIDER_ID
    return rollout, events, final


def project(cwd, rollout, events, final):
    return v4.project(raw(rollout), raw(events), final, prompt='Judge this synthetic passage.',
                      model='gpt-6.1-sol', reasoning='high', cwd=cwd)


def test_alias_preserves_original_byte_hashes_and_replays(tmp_path):
    rollout, events, final = alias_fixture(tmp_path)
    result = project(tmp_path, rollout, events, final)
    assert result['reported']['provider'] == 'cwr_no_retry'
    assert result['rollout_sha256'] == v4.v1.sha(raw(rollout))
    assert result['physical_contact_cardinality_proven'] is False
    (tmp_path / 'responses').mkdir()
    events_path = tmp_path / 'responses/events.jsonl'
    message = tmp_path / 'responses/message.json'
    original = tmp_path / 'original.jsonl'
    events_path.write_bytes(raw(events)); message.write_bytes(final); original.write_bytes(raw(rollout))
    receipt, artifacts = v4.capture(tmp_path, 'attempt', events_path=events_path, message_path=message,
        prompt='Judge this synthetic passage.', model='gpt-6.1-sol', reasoning='high',
        codex_home=tmp_path, started_at=datetime.now(timezone.utc), rollout_path=original)
    provider = {'receipt_policy': v4.POLICY, 'reported': receipt['reported'], 'provider_artifacts': artifacts}
    v4.verify(tmp_path, provider, prompt='Judge this synthetic passage.', model='gpt-6.1-sol', reasoning='high')
    provider['reported'] = dict(provider['reported'], provider='openai')
    with pytest.raises(ValueError, match='not replayable'):
        v4.verify(tmp_path, provider, prompt='Judge this synthetic passage.', model='gpt-6.1-sol', reasoning='high')


@pytest.mark.parametrize('field', ['session', 'turn', 'applied'])
def test_other_provider_rejected(tmp_path, field):
    rollout, events, final = alias_fixture(tmp_path)
    if field == 'session': rollout[0]['payload']['model_provider'] = 'openai'
    elif field == 'turn': rollout[5]['payload']['model_provider'] = 'openai'
    else:
        rollout.insert(6, {'type': 'event_msg', 'payload': {'type': 'thread_settings_applied',
            'thread_id': rollout[0]['payload']['id'], 'thread_settings': {'model': 'gpt-6.1-sol',
            'model_provider_id': 'openai', 'reasoning_effort': 'high', 'cwd': str(tmp_path)}}})
    with pytest.raises(ValueError): project(tmp_path, rollout, events, final)


def test_unclassifiable_and_duplicate_records_rejected(tmp_path):
    rollout, events, final = alias_fixture(tmp_path)
    rollout.insert(8, {'type': 'event_msg', 'payload': {'type': 'item_started'}})
    with pytest.raises(ValueError, match='unclassifiable'): project(tmp_path, rollout, events, final)
    rollout, events, final = alias_fixture(tmp_path)
    duplicate = raw(events).replace(b'"type":"agent_message"', b'"type":"tool_call","type":"agent_message"')
    with pytest.raises(ValueError, match='duplicate'):
        v4.project(raw(rollout), duplicate, final, prompt='Judge this synthetic passage.',
                   model='gpt-6.1-sol', reasoning='high', cwd=tmp_path)
