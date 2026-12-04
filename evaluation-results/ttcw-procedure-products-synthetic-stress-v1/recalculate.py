"""Reproduce arithmetic from disclosed observed aggregate counts only; no study inputs."""
import json
from fractions import Fraction
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ratio(numerator, denominator):
    value = Fraction(numerator, denominator)
    return {'numerator': numerator, 'denominator': denominator,
            'reduced': str(value), 'percent': f'{float(value * 100):.2f}'}


def main():
    data = json.loads(Path(__file__).with_name('aggregate-counts.json').read_text(encoding='utf-8'))
    cats = ('YES', 'NO', 'CANNOT_ASSESS')
    counts = data['verdict_counts']
    paired = data['paired_transitions_historical_to_candidate']
    require(data['admitted_responses'] + data['unavailable_responses'] == data['planned_responses'], 'response totals')
    require(data['planned_responses'] * 14 == data['planned_slots'], 'planned geometry')
    require(data['admitted_responses'] * 14 == data['available_slots'], 'available geometry')
    require(data['planned_slots_per_arm'] * 2 == data['planned_slots'], 'arm geometry')
    require(data['available_slots_per_arm'] * 2 == data['available_slots'], 'available arm geometry')
    require(sum(sum(row.values()) for row in paired.values()) == data['available_slots_per_arm'], 'paired total')
    require(data['available_slots_per_arm'] + data['unavailable_matched_test_pairs'] == data['planned_matched_test_pairs'], 'missing pairs')
    for cat in cats:
        require(sum(paired[cat].values()) == counts['historical'][cat], 'historical margin')
        require(sum(paired[row][cat] for row in cats) == counts['candidate'][cat], 'candidate margin')
    result = {'status': 'PASS_AGGREGATE_ARITHMETIC_ONLY',
              'response_completion': ratio(data['admitted_responses'], data['planned_responses']),
              'yes_retention': ratio(paired['YES']['YES'], counts['historical']['YES']), 'arms': {}}
    for arm in ('historical', 'candidate'):
        c = counts[arm]
        require(all(type(n) is int and n >= 0 for n in c.values()), 'invalid count')
        require(sum(c.values()) == data['planned_slots_per_arm'], 'verdict total')
        require(sum(c[k] for k in cats) == data['available_slots_per_arm'], 'available verdict total')
        matrix = data['repeat_transitions_repeat1_to_repeat2'][arm]
        total = sum(sum(row.values()) for row in matrix.values())
        agree = sum(matrix[k][k] for k in cats)
        for cat in cats:
            appearances = sum(matrix[cat].values()) + sum(matrix[k][cat] for k in cats)
            require(appearances == c[cat], 'repeat/category margin')
        rows = data['repeat_agreement_by_available_variant']
        require(len(rows) == 7 and len({r['variant'] for r in rows}) == 7, 'variant inventory')
        require(sum(r[arm] for r in rows) == agree, 'variant agreement sum')
        require(sum(r['denominator'] for r in rows) == total == 98, 'repeat denominator')
        require(total + data['unavailable_repeat_pairs_per_arm'] == data['planned_repeat_pairs_per_arm'], 'planned repeat denominator')
        result['arms'][arm] = {
            'yes_over_planned': ratio(c['YES'], data['planned_slots_per_arm']),
            'assessed_over_planned': ratio(c['YES'] + c['NO'], data['planned_slots_per_arm']),
            'abstention_over_available': ratio(c['CANNOT_ASSESS'], data['available_slots_per_arm']),
            'repeat_agreement': ratio(agree, total),
            'repeat_yes_agreement': matrix['YES']['YES'],
            'repeat_no_agreement': matrix['NO']['NO'],
            'repeat_abstention_agreement': matrix['CANNOT_ASSESS']['CANNOT_ASSESS'],
            'repeat_disagreement': total - agree}
    c, h = result['arms']['candidate'], result['arms']['historical']
    result['repeat_agreement_candidate_minus_historical'] = c['repeat_agreement']['numerator'] - h['repeat_agreement']['numerator']
    result['repeat_abstention_agreement_candidate_minus_historical'] = c['repeat_abstention_agreement'] - h['repeat_abstention_agreement']
    result['repeat_assessed_agreement_candidate_minus_historical'] = (c['repeat_yes_agreement'] + c['repeat_no_agreement']) - (h['repeat_yes_agreement'] + h['repeat_no_agreement'])
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
