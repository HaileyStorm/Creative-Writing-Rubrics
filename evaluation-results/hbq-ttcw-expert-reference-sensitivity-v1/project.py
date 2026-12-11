"""Project two retained TTCW aggregates without opening individual ballots."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

AGREEMENT_SHA = 'f5ea3019dbccf585b995c9d857eacef93b1f3afe95fb82913f9289c7fc80c758'
SENSITIVITY_SHA = '055991f041d57872ba2c47f660b330d88b7279c9cadeb5ad81651abe8970f623'

def load(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError('Retained aggregate changed')
    return json.loads(raw)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--agreement', type=Path, required=True)
    parser.add_argument('--sensitivity', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    agreement = load(args.agreement, AGREEMENT_SHA)
    sensitivity = load(args.sensitivity, SENSITIVITY_SHA)
    overall = agreement['overall']
    if agreement['stories'] != 36 or overall['cells'] != 504 or overall['total_ballots'] != 1512:
        raise ValueError('Unexpected agreement scope')
    if sensitivity['stories'] != 28 or sensitivity['reference_means_reproduced'] != 28:
        raise ValueError('Unexpected matched scope')
    cases = {}
    for name in ('one_ballot', 'one_per_criterion'):
        item = sensitivity['results'][name]
        cats = item['categories']
        if item['pairs'] != 22 or sum(cats[c]['pairs'] for c in ('robust', 'unresolved')) != 22:
            raise ValueError('Pair accounting differs')
        for method, total in (('hbq', 20), ('ttcw14', 15.5)):
            if sum(cats[c]['credits'][method] for c in ('robust', 'unresolved')) != total:
                raise ValueError('Method credit accounting differs')
        cases[name] = {'pairs': item['pairs'], 'original_reference_ties': item['original_reference_ties'],
                       'categories': {category: {'pairs': cats[category]['pairs'],
                                      'credits': {method: cats[category]['credits'][method]
                                                  for method in ('hbq', 'ttcw14')}}
                                      for category in ('robust', 'unresolved')}}
    result = {'policy': 'ttcw_expert_reference_public_projection_v1',
              'source_aggregate_sha256': {'agreement': AGREEMENT_SHA, 'sensitivity': SENSITIVITY_SHA},
              'expert_agreement': {'stories': agreement['stories'], 'criteria_per_story': agreement['criteria_per_story'],
                                   **{k: overall[k] for k in ('cells', 'total_ballots', 'yes_ballots',
                                     'yes_count_distribution', 'unanimous_cells', 'split_cells',
                                     'pairwise_agreement', 'chance_agreement_from_pooled_prevalence',
                                     'prevalence_adjusted_kappa')}},
              'matched_sensitivity': {'stories': sensitivity['stories'], 'plots': sensitivity['plots'], 'cases': cases}}
    encoded = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as f:
        f.write(encoded)
    print(sha256(encoded).hexdigest())

if __name__ == '__main__':
    main()
