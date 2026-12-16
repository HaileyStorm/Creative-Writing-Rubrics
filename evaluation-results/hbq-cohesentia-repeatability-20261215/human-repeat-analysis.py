"""Compare two saved CoheSentia passes against the same already-open references."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

PINS = {
    'repeat': '590d27927a27ac3da7b30d2c27d6f3ce05904acba78aa5d32dc00cbd37997372',
    'plan': '18cc8f39b2c8bb61dfbd70aea66e36e8f9258fa21ccdddefe7c8f13c84f49f63',
    'first': '4ebd9c4b3eed0b2a8e71425caf0e00614314c68d1ea70a39edf62048e8ae47e6',
    'reference': '81b55120a400ad64035c8c8507bf92780b6366a4c36d693243aa2d9343239652',
}


def load(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[pin]:
        raise ValueError('Changed source: ' + pin)
    return json.loads(raw)


def sign(x):
    return (x > 0) - (x < 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repeat', type=Path, required=True)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--first', type=Path, required=True)
    parser.add_argument('--reference', type=Path, required=True)
    args = parser.parse_args()
    rep = load(args.repeat, 'repeat')
    plan = load(args.plan, 'plan')
    first = load(args.first, 'first')
    ref = load(args.reference, 'reference')
    if (rep['plan_sha256'] != PINS['plan'] or rep['first_prediction_sha256'] != PINS['first']
            or ref['prediction_sha256'] != PINS['first'] or rep['replayed_second_native_receipts'] != 24
            or len(rep['rows']) != 12 or len(plan['cases']) != 12):
        raise ValueError('Study bindings differ')
    cases = []
    for n, (row, entry) in enumerate(zip(rep['rows'], plan['cases'], strict=True), 1):
        ordinal = entry['source_ordinal']
        old, reference = first['rows'][ordinal-1], ref['rows'][ordinal-1]
        if (row['ordinal'] != n or entry['ordinal'] != n or old['ordinal'] != ordinal
                or reference['ordinal'] != ordinal or entry['sourceKey'] != old['sourceKey']
                or old['sourceKey'] != reference['sourceKey'] or entry['storyID'] != old['storyID']
                or old['storyID'] != reference['storyID'] or row['stratum'] != entry['stratum']):
            raise ValueError('Selected story identity differs')
        if (Fraction(str(row['first_canonical'])) != Fraction(str(old['cwr']['canonical']))
                or Fraction(str(row['first_projection'])) != Fraction(old['cwr']['confidence_projection'])
                or Fraction(str(row['first_direct'])) != Fraction(str(old['direct']))):
            raise ValueError('Original prediction differs')
        human = reference['holistic']
        if human['state'] != 'accepted' or human['consensus'] is None:
            raise ValueError('Human reference unavailable')
        cases.append((row, Fraction(str(human['consensus']))))
    result = {f'{pass_}_{method}': {'correct': 0, 'tie': 0, 'wrong': 0}
              for pass_ in ('first', 'second') for method in ('canonical', 'projection', 'direct')}
    ref_ties = 0
    for (a, ah), (b, bh) in combinations(cases, 2):
        reference_order = sign(ah - bh)
        if not reference_order:
            ref_ties += 1
            continue
        for key, counts in result.items():
            order = sign(Fraction(str(a[key])) - Fraction(str(b[key])))
            counts['tie' if not order else 'correct' if order == reference_order else 'wrong'] += 1
    strict = 66 - ref_ties
    for counts in result.values():
        if sum(counts.values()) != strict:
            raise ValueError('Pair partition differs')
        counts['credit'] = str(Fraction(2*counts['correct'] + counts['tie'], 2*strict))
    output = {'policy': 'cohesentia_repeat_human_alignment_v1', 'inputs_sha256': PINS,
              'planned_cases': 12, 'matched_cases': len(cases), 'pairs': 66,
              'reference_ties': ref_ties, 'strict_reference_pairs': strict, 'methods': result,
              'limitations': 'Post-hoc 12-story sample selected after first scores, balanced six original-ceiling and six below-ceiling. Both passes are the same requested model and reuse stories and trained-rater means. This is not a population estimate, calibration test, independent validation, or new human judgment.'}
    print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
