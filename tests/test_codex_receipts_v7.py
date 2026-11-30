import copy
import pytest
from hbqrs import codex_receipts_v5 as v5, codex_receipts_v7 as v7
from test_codex_receipts import raw, TURN
from test_codex_receipts_v4 import alias_fixture


def qualify_instructions(monkeypatch, home):
    home.mkdir(parents=True, exist_ok=True)
    source = b'Synthetic global instructions.\n'
    (home / 'AGENTS.md').write_bytes(source)
    wrapped = '# AGENTS.md instructions\n\n<INSTRUCTIONS>\n' + source.decode().strip() + '\n</INSTRUCTIONS>'
    monkeypatch.setattr(v7, 'SOURCE_SHA256', v7.v1.sha(source))
    monkeypatch.setattr(v7, 'INSTRUCTIONS_SHA256', v7.v1.sha(wrapped.encode()))
    monkeypatch.setattr(v7, 'INSTRUCTIONS_BYTES', len(wrapped.encode()))
    for key, value in [('global_instructions_source_sha256', v7.SOURCE_SHA256),
                       ('global_instructions_sha256', v7.INSTRUCTIONS_SHA256),
                       ('global_instructions_bytes', v7.INSTRUCTIONS_BYTES)]:
        monkeypatch.setitem(v7.LAUNCH_POLICY, key, value)
    return wrapped


def extra_message(wrapped, environment='Synthetic environment.'):
    return {'type': 'response_item', 'payload': {'type': 'message', 'role': 'user',
        'content': [{'type': 'input_text', 'text': wrapped}, {'type': 'input_text', 'text': environment}],
        'internal_chat_message_metadata_passthrough': {'turn_id': TURN, 'create_time': 123,
            'content_item_metadata': [{}, {}], 'content_item_kinds': list(v7.EXTRA_KINDS)}}}


def project(tmp_path, rollout, events, final):
    return v7.project(raw(rollout), raw(events), final, prompt='Judge this synthetic passage.',
                      model='gpt-6.1-sol', reasoning='high', cwd=tmp_path)


def test_augmented_condition_preserves_original_bytes_and_environment_evidence(tmp_path, monkeypatch):
    wrapped = qualify_instructions(monkeypatch, tmp_path / 'home')
    rollout, events, final = alias_fixture(tmp_path)
    extra = extra_message(wrapped)
    rollout.insert(4, extra)
    result = project(tmp_path, rollout, events, final)
    assert result['policy'] == v7.POLICY and result['input_condition'] == v7.INPUT_CONDITION
    assert result['augmented_context']['environment_sha256'] == v7.v1.sha(b'Synthetic environment.')
    assert result['augmented_context']['message_line_sha256'] == v7.v1.sha(raw([extra]).rstrip(b'\n'))
    assert result['rollout_sha256'] == v7.v1.sha(raw(rollout))
    with pytest.raises(ValueError, match='unexpected user message'):
        v5.project(raw(rollout), raw(events), final, prompt='Judge this synthetic passage.',
                   model='gpt-6.1-sol', reasoning='high', cwd=tmp_path)


@pytest.mark.parametrize('change', ['missing', 'duplicate', 'instructions', 'kind', 'part', 'turn'])
def test_augmented_context_drift_rejected(tmp_path, monkeypatch, change):
    wrapped = qualify_instructions(monkeypatch, tmp_path / 'home')
    rollout, events, final = alias_fixture(tmp_path)
    extra = extra_message(wrapped); rollout.insert(4, extra)
    if change == 'missing': rollout.pop(4)
    elif change == 'duplicate': rollout.insert(4, copy.deepcopy(extra))
    elif change == 'instructions': extra['payload']['content'][0]['text'] += ' changed'
    elif change == 'kind': extra['payload']['internal_chat_message_metadata_passthrough']['content_item_kinds'] = ['unknown']
    elif change == 'part': extra['payload']['content'][1]['type'] = 'input_image'
    elif change == 'turn': extra['payload']['internal_chat_message_metadata_passthrough']['turn_id'] = 'foreign'
    with pytest.raises(ValueError): project(tmp_path, rollout, events, final)


def test_instruction_source_wrapper_and_drift(tmp_path, monkeypatch):
    wrapped = qualify_instructions(monkeypatch, tmp_path)
    binding = v7.instruction_source_binding(tmp_path)
    assert binding['wrapped_sha256'] == v7.v1.sha(wrapped.encode())
    (tmp_path / 'AGENTS.md').write_bytes(b'changed')
    with pytest.raises(ValueError, match='source differs'): v7.instruction_source_binding(tmp_path)
