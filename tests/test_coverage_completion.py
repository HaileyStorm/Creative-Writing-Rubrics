"""Targeted finite completion regression at a subnormal coverage boundary."""
import json
import math
from copy import deepcopy

import pytest

from hbqrs import core, coverage_boundary, scoring_completion_envelope, completion_readiness
from test_longform_runner import _catalog


def test_exact_policy_applies_to_each_completion(tmp_path):
    registry, bundles = _catalog(tmp_path)
    modules = json.loads(registry.read_bytes())
    template = modules[0]['tree'][0]
    ids = ['craft.synthetic.q' + str(i) for i in range(4)]
    modules[0]['tree'] = [dict(deepcopy(template), id=q, criterion_key=q) for q in ids]
    bundle = json.loads(bundles.read_bytes())[0]
    u = math.ulp(0.0)
    bundle['domains'] = [{'domain_id': 'd' + str(i), 'points': points,
        'components': [{'module_id': modules[0]['module_id'], 'weight': 1.0, 'include_question_ids': [qid]}]}
        for i, (qid, points) in enumerate(zip(ids, [u, 6*u, 15*u, 0.0]))]
    bundle['coverage_policy']['minimum_weighted_coverage'] = 1.0
    bank = [{'artifact_id': 'invented', 'bundle_id': bundle['bundle_id'], 'question_id': qid,
             'verdict': 'CANNOT_ASSESS' if i == 3 else 'YES', 'confidence': 0.8,
             'evidence': [] if i == 3 else [{'reference': 'invented', 'summary': 'Synthetic.'}], 'note': 'Synthetic.'}
            for i, qid in enumerate(ids)]
    original = deepcopy((modules, bundle, bank))
    legacy = completion_readiness.readiness(modules, bundle, bank, artifact_id='invented', admission_policy='strict_import_v3', max_cases=3)
    exact = completion_readiness.readiness(modules, bundle, bank, artifact_id='invented', admission_policy='strict_import_v3', max_cases=3, coverage_threshold_policy=coverage_boundary.EXACT)
    assert legacy['historical_report']['status'] == 'PROVISIONAL'
    assert exact['historical_report']['status'] == 'SCORED'
    assert legacy['completion_envelope']['non_scored_completions'] == 3
    assert exact['completion_envelope']['non_scored_completions'] == 0
    assert exact['completion_readiness']['status'] == 'AVAILABLE'
    assert exact['completion_envelope']['coverage_threshold'] == coverage_boundary.binding()
    assert original == (modules, bundle, bank)
    with pytest.raises(ValueError, match='finite completion only'):
        completion_readiness.readiness(modules, bundle, bank, artifact_id='invented', completion_method='grouped', coverage_threshold_policy=coverage_boundary.EXACT)


def test_verified_pair_requires_both_frozen_exact_bindings(tmp_path, monkeypatch):
    from copy import deepcopy
    from hbqrs.verified_pair_completion import compare_verified_completion_runs
    import test_verified_pair_comparison as fixture
    original = fixture.build_fixture
    def exact_builder(*args, **kwargs):
        return original(*args, **kwargs, response_schema_mode='batch_question_ids_v1', coverage_threshold_policy=coverage_boundary.EXACT)
    monkeypatch.setattr(fixture, 'build_fixture', exact_builder)
    left, left_frozen = fixture.make_run(tmp_path/'left', 'left')
    right, right_frozen = fixture.make_run(tmp_path/'right', 'right')
    result = compare_verified_completion_runs(left, left_frozen, right, right_frozen, coverage_threshold_policy=coverage_boundary.EXACT)
    assert result['completion']['policy'] == 'verified_binary_pair_completion_decimal_coverage_v1'
    assert result['completion']['left']['status'] == result['completion']['right']['status'] == 'AVAILABLE'
    assert result['completion']['relation'] == 'INCONCLUSIVE'
    with pytest.raises(core.HBQError, match='historical coverage only'):
        compare_verified_completion_runs(left, left_frozen, right, right_frozen)
    changed = deepcopy(right_frozen)
    changed['execution']['coverage_threshold']['implementation_sha256'] = '0'*64
    with pytest.raises(core.HBQError):
        compare_verified_completion_runs(left, left_frozen, right, changed, coverage_threshold_policy=coverage_boundary.EXACT)


def test_exact_completion_withholds_when_na_has_no_score(tmp_path):
    registry, bundles = _catalog(tmp_path)
    modules = json.loads(registry.read_bytes())
    bundle = json.loads(bundles.read_bytes())[0]
    qid = modules[0]['tree'][0]['id']
    verdicts = [{'artifact_id': 'invented', 'bundle_id': bundle['bundle_id'], 'question_id': qid,
                 'verdict': 'CANNOT_ASSESS', 'confidence': 0.5, 'evidence': [], 'note': 'Unavailable.'}]
    result = scoring_completion_envelope.completion_envelope(modules, bundle, verdicts, artifact_id='invented',
        admission_policy='strict_import_v3', max_cases=3, coverage_threshold_policy=coverage_boundary.EXACT)
    assert result['status'] == 'INDETERMINATE_NON_SCORED_COMPLETION'
    assert result['non_scored_completions'] == 1
    assert result['numeric_completion_bounds'] is None


def test_exact_incomparable_uses_requested_policy_without_envelope(monkeypatch):
    from hbqrs import verified_pair_completion
    monkeypatch.setattr(verified_pair_completion, 'compare_verified_binary_runs',
                        lambda *_: {'relation': 'INCOMPARABLE', 'reason': 'configuration_differs'})
    result = verified_pair_completion.compare_verified_completion_runs(None, {}, None, {}, coverage_threshold_policy=coverage_boundary.EXACT)
    assert result['completion'] == {'policy': 'verified_binary_pair_completion_decimal_coverage_v1',
                                    'relation': 'INCOMPARABLE', 'reason': 'configuration_differs'}
