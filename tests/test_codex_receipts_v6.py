import pytest
from hbqrs import codex_receipts_v5 as v5, codex_receipts_v6 as v6
from test_codex_receipts import raw
from test_codex_receipts_v4 import alias_fixture


def test_v6_preserves_exact_v5_projection_and_policy(tmp_path):
    rollout, events, final = alias_fixture(tmp_path)
    args = dict(prompt='Judge this synthetic passage.', model='gpt-6.1-sol', reasoning='high', cwd=tmp_path)
    prior = v5.project(raw(rollout), raw(events), final, **args)
    result = v6.project(raw(rollout), raw(events), final, **args)
    assert result['v5_projection'] == prior
    assert result['v5_projection']['policy'] == v5.POLICY
    assert result['policy'] == v6.POLICY and result['launch_policy']['goals'] is False
    assert 'goals' not in v5.LAUNCH_POLICY
    assert result['v5_projection']['rollout_sha256'] == v5.v1.sha(raw(rollout))
    rollout.insert(6, {'type': 'response_item', 'payload': {'type': 'configuration_update', 'additional_tools': []}})
    with pytest.raises(ValueError, match='additional_tools'):
        v6.project(raw(rollout), raw(events), final, **args)
