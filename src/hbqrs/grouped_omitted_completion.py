"""Grouped completion with omitted selected criteria treated as unassessed.

Synthetic records exist only inside the scorer and are not judgments or evidence.
"""
from copy import deepcopy
import hashlib
import json

from . import core, coverage_boundary, scoring_v2, scoring_grouped_completion

POLICY = 'guarded_grouped_omitted_completion_v1'


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest()


def grouped_omitted_envelope(modules, bundle, verdicts, artifact_id, task_contract=None, *,
                             admission_policy='strict_import_v2',
                             coverage_threshold_policy=coverage_boundary.HISTORICAL):
    """Evaluate the original admitted bank, allowing omitted selected questions.

    Other grouped fixed-gate, fixed-domain and work guards remain in force.
    Original and scorer-only completed inputs are bound separately.
    """
    if admission_policy not in ('strict_import_v2', 'strict_import_v3', 'strict_import_v4', 'strict_import_v5', 'strict_import_v6', 'strict_import_v7'):
        raise ValueError('strict import v2 or later is required')
    if type(artifact_id) is not str or not artifact_id.strip():
        raise ValueError('a nonblank artifact_id is required')
    original_hash = _digest((modules, bundle, verdicts, artifact_id, task_contract))
    admission = scoring_v2.validate_import_admission(modules, bundle, verdicts, artifact_id=artifact_id,
                                                       task_contract=task_contract, admission_policy=admission_policy)
    selected = core.compiled_questions(core.compile_bundle(modules, bundle, task_contract=task_contract))
    selected_ids = [r['question']['id'] for r in selected]
    given_ids = [r['question_id'] for r in verdicts]
    if len(selected_ids) != len(set(selected_ids)) or len(given_ids) != len(set(given_ids)) or not set(given_ids) <= set(selected_ids):
        raise ValueError('selected or supplied question identities are invalid')
    omitted = set(selected_ids) - set(given_ids)
    synthetic = deepcopy(verdicts)
    for qid in sorted(omitted):
        synthetic.append({'artifact_id': artifact_id, 'bundle_id': bundle['bundle_id'],
                          'question_id': qid, 'verdict': 'CANNOT_ASSESS', 'confidence': 0.0,
                          'evidence': [], 'note': 'Scorer-only omitted criterion; no judgment asserted.'})
    historical = core.score_bundle(modules, bundle, verdicts, artifact_id=artifact_id, task_contract=task_contract)
    coverage_boundary.apply_policy(historical, modules, bundle, task_contract=task_contract, policy=coverage_threshold_policy)
    grouped = scoring_grouped_completion.grouped_completion_envelope(
        modules, bundle, synthetic, artifact_id, task_contract, admission_policy=admission_policy,
        coverage_threshold_policy=coverage_threshold_policy)
    if (historical['status'] != grouped['historical_status']
            or historical['final_score'] != grouped['historical_final_score']):
        raise ValueError('Synthetic omissions changed the historical score')
    if (coverage_threshold_policy == coverage_boundary.EXACT
            and historical['coverage_decision'] != grouped['original_coverage_decision']):
        raise ValueError('Synthetic omissions changed the coverage decision')
    if original_hash != _digest((modules, bundle, verdicts, artifact_id, task_contract)):
        raise RuntimeError('input mutation detected')
    result = {'policy': POLICY, 'original_input_sha256': original_hash,
            'original_admission': admission, 'omitted_questions': len(omitted),
            'omitted_score_or_gate_questions': sum(r['question']['id'] in omitted and r['role'] != 'supplemental' for r in selected),
            'grouped_envelope': grouped, 'lower': grouped['lower'], 'upper': grouped['upper'],
            'limitations': 'Omitted criteria are scorer-only unassessed inputs, not judgments or evidence. '
                           'Grouped guards apply. Bounds use fixed other verdicts and historical score rounding; '
                           'they are not confidence intervals, proof of human alignment or provider execution.'}
    if coverage_threshold_policy == coverage_boundary.EXACT:
        result['policy'] = 'guarded_grouped_omitted_completion_decimal_coverage_v1'
        result['coverage_threshold'] = coverage_boundary.binding()
        result['original_coverage_decision'] = historical['coverage_decision']
        result['limitations'] += ' Coverage eligibility uses the bound decimal policy.'
    return result
