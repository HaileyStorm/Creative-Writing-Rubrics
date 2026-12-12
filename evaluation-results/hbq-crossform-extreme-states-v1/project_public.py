"""Project a bounded cross-form comparison from retained aggregate evidence."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

PINS = {
    'poetry': '883bbce50d6f581be3f6c10f322645445f5aad8de998e028268337c417471688',
    'fiction': '35d3a2226f1ccf99d5602f6f7ae2d62f369b8d8db92416a6155d349af7b4c83e',
    'prompt_comparison': '7845c21f30220b480ae11c751575d959ddef95a535ae2d89c97b373d685adaac',
    'score_readback': '3346359246f0ae9edcf73f89d40840870b9b55f49f8bb1e7751aa3f4efdb3da6',
}


def load(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError('Saved input differs: ' + path.name)
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in PINS:
        parser.add_argument('--' + name.replace('_', '-'), type=Path, required=True)
    args = parser.parse_args()
    docs = {name: load(getattr(args, name), pin) for name, pin in PINS.items()}
    p, f = docs['poetry']['criteria'], docs['fiction']['criteria']
    shared = set(p) & set(f)
    if len(shared) != 61:
        raise ValueError('Unexpected shared criterion population')
    extreme = sorted(q for q in shared if p[q]['poetry_states'] == {'YES': 11}
                     and f[q]['psychdepth_states'] == {'NO': 51})
    sample = docs['prompt_comparison']
    if extreme != sorted(row['question_id'] for row in sample['criteria']) or len(extreme) != 7:
        raise ValueError('Selected criteria differ')
    r = docs['score_readback']
    if r != {'poetry_scores_checked': 11, 'fiction_scores_checked': 51, 'selected_criteria': 7,
             'poetry_yes': 77, 'fiction_no': 357, 'matches_saved_aggregate': True}:
        raise ValueError('Independent score-readback summary differs')
    rows = []
    for row in sample['criteria']:
        rows.append({'question_id': row['question_id'], 'poetry_yes': 11, 'fiction_no': 51,
                     'sample_question_fields_match': all(row['sample_payload_field_equality'].values()),
                     'sample_role_matches': row['sample_role_equal'],
                     'sample_domain_matches': row['sample_domain_equal'],
                     'sample_batch_overlap': row['sample_batch_id_overlap']})
    output = {'policy': 'cwr_cross_form_extreme_states_public_v1', 'input_sha256': PINS,
              'scope': sample['scope'], 'sample_context': sample['sample_context'],
              'criteria': rows, 'constant_state_categories': sample['constant_state_categories'],
              'limits': [
                  'Post-hoc extremes from two exposed, selected cohorts; poetry had one failed excluded case.',
                  'Saved effective score states, not human correctness labels or new independent votes.',
                  'Question IDs and one sampled prompt pair do not establish equivalent complete prompts or all-run conditions.',
                  'Cohorts, genres, sources, text, bundles, contexts, question batches and group sizes differ.',
                  'No causal claim, estimate of error rate, population generalization, provider attestation or promotion follows.',
              ]}
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
