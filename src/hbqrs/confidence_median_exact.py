"""Opt-in exact-binary-weight confidence median projection; does not rescore."""
from fractions import Fraction
from hbqrs import core

POLICY = 'exact_binary_confidence_median_v1'

def median(values):
    """Lower weighted median of the actual compiled binary64 weights."""
    ordered = sorted((confidence, Fraction.from_float(float(weight)))
                     for confidence, weight in values if weight > 0)
    total = sum((weight for _, weight in ordered), Fraction())
    if not total:
        return None
    running = Fraction()
    for confidence, weight in ordered:
        running += weight
        if running * 2 >= total:
            return round(float(confidence), 4)
    raise AssertionError('positive finite weights must have a median')

def project(modules, bundle, verdicts, *, task_contract=None):
    """Recompute role medians from compiled weights and normalized verdicts.

    This projection assumes the caller supplies the original scoring inputs;
    it does not authenticate them or alter scores, old reports or receipts.
    """
    compiled = core.compile_bundle(modules, bundle, task_contract=task_contract)
    by_id, issues = core._verdict_index(verdicts)
    penalties = [r for g in compiled['penalty_groups'] for r in g['questions']]
    groups = {'domain': compiled['domain_questions'], 'hard_gate': compiled['hard_gates'],
              'penalty': penalties, 'supplemental': compiled['supplemental_questions']}
    selected = {}
    for role in ('domain', 'hard_gate', 'supplemental', 'penalty'):
        for record in groups[role]:
            selected.setdefault(str(record['question']['id']), record)
    normalized = {qid: core._get_verdict(record, by_id, issues) for qid, record in selected.items()}
    states = {qid: str(value['verdict']) for qid, value in normalized.items()}
    core._enforce_subjective_ladders(compiled, states, issues)
    results = {}
    for role, records in groups.items():
        values = [(float(normalized[str(r['question']['id'])]['confidence']), float(r['effective_weight']))
                  for r in records if states[str(r['question']['id'])] in {'YES', 'NO'}]
        results[role] = median(values)
    return {'policy': POLICY, 'weight_basis': 'exact_binary64_compiled_effective_weights',
            'tie_rule': 'lower_confidence', 'roles': results,
            'limitations': 'Uncalibrated confidence diagnostics only; input provenance is not verified.'}
