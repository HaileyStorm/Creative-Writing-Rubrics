"""Project only aggregate diagnostic and lexical-control counts."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('aggregate', type=Path)
parser.add_argument('lexical_controls', type=Path)
parser.add_argument('predictions', type=Path)
args = parser.parse_args()

def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Private source bytes changed')
    return json.loads(raw)

data = read(args.aggregate, '1163536766612b7095f56935de468f1b044059ba1f5518d57f9c94518660b60a')
controls = read(args.lexical_controls, '26e9b3db0453751accb4120f3e90ded0785c67f1bbd9b62160822fa5fdc37637')
predictions = read(args.predictions, 'ccd7dd003331bc94cb4aa10f5967a5b00ac0b61c67763f20ae9d151a3a7b4735')
if (data['run_status'] != 'completed' or data['completed_cases'] != 6
        or data['planned_pairs'] != 3 or controls['plan_sha256'] != data['plan_sha256']
        or predictions['plan_sha256'] != data['plan_sha256'] or len(predictions['rows']) != 6):
    raise ValueError('Study is incomplete or bindings differ')
score_saturation = {}
for method, maximum in [('canonical', 100), ('confidence_projection', 1), ('direct', 5)]:
    values = [row['direct'] if method == 'direct' else row['cwr'][method] for row in predictions['rows']]
    assessed = [Fraction(str(value)) for value in values if value is not None]
    score_saturation[method] = {'assessed': len(assessed), 'planned': 6,
        'at_maximum': sum(value == maximum for value in assessed),
        'upper_ten_percent': sum(value >= Fraction(9, 10)*maximum for value in assessed)}
by_key = {row['sourceKey']: row for row in controls['rows']}
if set(by_key) != {f'{name}-{variant}' for name in 'ABC' for variant in ('loop', 'progress')}:
    raise ValueError('Lexical case inventory differs')
transitions = Counter()
lexical = {'fewer_repeated_windows': Counter(), 'shorter': Counter()}
for pair in data['pairs']:
    if pair['state'] != 'complete':
        raise ValueError('Pair incomplete')
    name = pair['pair']
    for change in pair['criterion_transitions']:
        transitions[(change['question_id'], change['progress'], change['loop'])] += 1
    progress, loop = by_key[f'{name}-progress'], by_key[f'{name}-loop']
    for method, field in [('fewer_repeated_windows', 'repeat_fraction'), ('shorter', 'words_regex')]:
        a, b = progress[field], loop[field]
        lexical[method]['progress_higher' if a < b else 'tie' if a == b else 'loop_higher'] += 1
output = {'policy': 'refrain_loop_public_summary_v1', 'planned_pairs': 3,
          'completed_pairs': 3, 'completed_cases': 6, 'comparisons': data['comparisons'],
          'score_saturation': score_saturation,
          'lexical_controls': {key: dict(value) for key, value in lexical.items()},
          'criterion_transitions': [{'question_id': q, 'progress': a, 'loop': b, 'pairs': n}
                                    for (q, a, b), n in sorted(transitions.items())],
          'plan_sha256': data['plan_sha256'], 'prediction_sha256': data['prediction_sha256'],
          'private_aggregate_sha256': '1163536766612b7095f56935de468f1b044059ba1f5518d57f9c94518660b60a',
          'lexical_controls_sha256': '26e9b3db0453751accb4120f3e90ded0785c67f1bbd9b62160822fa5fdc37637',
          'limitations': data['limitations']}
print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))
