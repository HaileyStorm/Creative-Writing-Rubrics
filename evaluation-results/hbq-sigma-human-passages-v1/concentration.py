"""Summarize concentration and ties in the published Sigma development aggregate."""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
EXPECTED = 'd7f1661f5a991b3b104bd780990c85005185c0a9070db7db08490d0f23554c41'
MAPPING = {
    'grammar': ('core.mechanics_and_presentation.grammar', 'grammar_cohesion'),
    'coherence': ('craft.narrative.plot_and_causality.causal_chain', 'coherence'),
    'language_use': ('core.voice_and_stylistic_identity.distinctive', 'language_use'),
    'engagement': ('craft.narrative.narrative_momentum.voice_pull', 'engagement'),
}

def main():
    raw = (HERE / 'aggregate.json').read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('Original aggregate changed')
    data = json.loads(raw)
    if data['planned_cases'] != 25 or data['completed_cases'] != 25:
        raise ValueError('Unexpected study denominator')
    rows = {}
    for label, (leaf, direct) in MAPPING.items():
        states = data['cwr_state_distributions'][leaf]
        values = data['direct_rating_distributions'][direct]
        match = data['matched_dimensions'][label]
        if (set(states) - {'YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS'} or
                sum(states.values()) != 25 or sum(values.values()) != 25 or
                match['matched_slots'] != 250):
            raise ValueError('Unexpected state or denominator')
        numbers = {Decimal(k): v for k, v in values.items()}
        if any(x < 1 or x > 5 for x in numbers):
            raise ValueError('Unexpected direct rating')
        cwr = match['methods']['cwr']
        comp = match['methods']['direct']
        for method in (cwr, comp):
            if method['agreement'] + method['opposition'] + method['either_tie'] != 250:
                raise ValueError('Pair/reviewer totals do not reconcile')
            if not 0 <= method['model_ties'] <= 250:
                raise ValueError('Invalid model-tie count')
        rows[label] = {
            'cwr_leaf': leaf, 'cwr_states': states,
            'direct_rating_dimension': direct, 'direct_distinct_values': len(numbers),
            'direct_observed_minimum': str(min(numbers)), 'direct_observed_maximum': str(max(numbers)),
            'direct_exact_scale_floor_count': numbers.get(Decimal(1), 0),
            'direct_exact_scale_ceiling_count': numbers.get(Decimal(5), 0),
            'direct_near_floor_count': sum(v for k, v in numbers.items() if k <= Decimal('1.4')),
            'direct_near_ceiling_count': sum(v for k, v in numbers.items() if k >= Decimal('4.6')),
            'matched_pair_reviewer_slots': 250, 'cwr_model_ties': cwr['model_ties'],
            'direct_model_ties': comp['model_ties'],
            'cwr_mean_credit': cwr['equal_prompt_mean_credit'],
            'direct_mean_credit': comp['equal_prompt_mean_credit'],
        }
    result = {
        'policy': 'sigma_passage_concentration_v1', 'source_aggregate_sha256': EXPECTED,
        'cases': 25, 'dimensions': rows,
        'scale_definition': 'Direct ratings are on a 1–5 scale; near extremes use the inclusive bottom/top 10% of that range (<=1.4 and >=4.6).',
        'limitations': [
            'The CWR items are binary criteria, not a full scalar CWR score; YES/NO prevalence is not a whole-rubric floor or ceiling.',
            'Each pair is represented for multiple reviewers, so 250 pair/reviewer slots are dependent and are not 250 independent pairs.',
            'A tie by either model or reviewer receives half credit; this is not strict accuracy.',
            'Different selected craft and human dimensions, missing original premises, repeated writers/reviewers and prior exposure limit interpretation.',
            'This is a descriptive development analysis, not human validation, a causal comparison or candidate promotion.']}
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))

if __name__ == '__main__':
    main()
