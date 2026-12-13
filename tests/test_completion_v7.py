"""Completion supports v7's original-bank admission without changing its extrema."""
import copy
import json

import pytest

from hbqrs import completion_readiness, core, scoring_completion_envelope
from test_absence_contract_v2 import contract


def test_v7_completion_admission_and_conservative_bounds(modules, bundles, tmp_path, capsys):
    bundle = core.resolve_bundle(bundles, 'prose.short_story')
    task = contract(2)
    rows = core.compiled_questions(core.compile_bundle(modules, bundle, task_contract=task))
    records = [{'artifact_id': 'synthetic', 'bundle_id': bundle['bundle_id'],
                'question_id': row['question']['id'], 'verdict': 'YES', 'confidence': 1.0,
                'evidence': [{'reference': str(i), 'summary': 'Synthetic evidence.'} for i in
                             range(max(1, int(row['question'].get('evidence_policy', {}).get('minimum_references', 0))))]}
               for row in rows]
    domain_id = next(r['question']['id'] for r in rows if r['role'] == 'domain')
    next(r for r in records if r['question_id'] == domain_id)['verdict'] = 'CANNOT_ASSESS'
    options = dict(artifact_id='synthetic', task_contract=task)
    legacy = completion_readiness.readiness(modules, bundle, records, admission_policy='strict_import_v6', **options)
    result = completion_readiness.readiness(modules, bundle, records, admission_policy='strict_import_v7', **options)
    assert result['completion_envelope']['admission']['policy'] == 'strict_import_v7'
    assert result['completion_readiness'] == legacy['completion_readiness']
    assert result['completion_envelope']['completion_states'] == ['NO', 'YES', 'NOT_APPLICABLE']
    grouped = completion_readiness.readiness(modules, bundle, records, admission_policy='strict_import_v7',
                                               completion_method='grouped', **options)
    assert grouped['completion_envelope']['admission']['policy'] == 'strict_import_v7'
    assert grouped['completion_readiness']['bounds'] == result['completion_readiness']['bounds']
    omitted = [r for r in records if r['question_id'] != domain_id]
    expanded = completion_readiness.readiness(modules, bundle, omitted, admission_policy='strict_import_v7',
                                                completion_method='grouped_omitted', **options)
    assert expanded['completion_envelope']['original_admission']['policy'] == 'strict_import_v7'
    assert expanded['completion_readiness']['bounds'] == grouped['completion_readiness']['bounds']

    invalid = copy.deepcopy(records)
    gate = next(r for r in invalid if r['question_id'].endswith('.prohibition'))
    gate.update(verdict='NOT_APPLICABLE', note='Synthetic reason')
    for method in ('finite', 'grouped', 'grouped_omitted'):
        with pytest.raises(core.HBQError, match='absence gate'):
            completion_readiness.readiness(modules, bundle, invalid, admission_policy='strict_import_v7',
                                            completion_method=method, **options)

    unknown_gate = copy.deepcopy(records)
    next(r for r in unknown_gate if r['question_id'].endswith('.prohibition'))['verdict'] = 'CANNOT_ASSESS'
    conservative = completion_readiness.readiness(modules, bundle, unknown_gate,
                                                     admission_policy='strict_import_v7', **options)
    assert conservative['completion_envelope']['admission']['policy'] == 'strict_import_v7'
    assert conservative['completion_readiness']['status'] == 'UNAVAILABLE'

    verdict_path, contract_path = tmp_path / 'bank.json', tmp_path / 'contract.json'
    verdict_path.write_text(json.dumps(records), encoding='utf-8')
    contract_path.write_text(json.dumps(task), encoding='utf-8')
    assert completion_readiness.main(['prose.short_story', str(verdict_path), '--artifact-id', 'synthetic',
                                      '--task-contract', str(contract_path), '--admission-policy', 'strict_import_v7']) == 0
    assert json.loads(capsys.readouterr().out)['completion_envelope']['admission']['policy'] == 'strict_import_v7'
    assert scoring_completion_envelope.main(['prose.short_story', str(verdict_path), '--artifact-id', 'synthetic',
                                             '--task-contract', str(contract_path), '--admission-policy', 'strict_import_v7']) == 0
    assert json.loads(capsys.readouterr().out)['admission']['policy'] == 'strict_import_v7'
