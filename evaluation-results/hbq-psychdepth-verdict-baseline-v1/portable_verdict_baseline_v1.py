"""Leave-one-case-out modal baseline for saved PsychDepth criterion states.

This forecasts recorded judge states, not literary correctness. If training
counts tie for the mode, the baseline abstains instead of guessing.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--coverage', type=Path, required=True)
source = parser.parse_args().coverage
raw = source.read_bytes()
pin = '35d3a2226f1ccf99d5602f6f7ae2d62f369b8d8db92416a6155d349af7b4c83e'
if sha256(raw).hexdigest() != pin:
    raise ValueError('Saved coverage differs')
data = json.loads(raw)
states = ('YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS')
result = Counter()
for item in data['criteria'].values():
    counts = item['psychdepth_states']
    if sum(counts.values()) != data['scope']['cases'] or set(counts) - set(states):
        raise ValueError('Unexpected criterion counts')
    for held_state, n in counts.items():
        # All cases with this held state have the same training-count vector.
        training = {s: counts.get(s, 0) - (s == held_state) for s in states}
        maximum = max(training.values())
        winners = [s for s, count in training.items() if count == maximum]
        if len(winners) != 1:
            result['abstained'] += n
        else:
            result['predicted'] += n
            result['correct'] += n * (winners[0] == held_state)
            result['incorrect'] += n * (winners[0] != held_state)
    result['constant_criteria'] += len(counts) == 1
total = sum(data['scope']['psychdepth_states'].values())
if result['predicted'] + result['abstained'] != total or result['correct'] + result['incorrect'] != result['predicted']:
    raise ValueError('Position accounting differs')
out = {'policy': 'psychdepth_leave_one_case_out_modal_recorded_state_v1',
       'source_sha256': pin, 'cases': data['scope']['cases'], 'criteria': len(data['criteria']),
       'positions': total, **dict(result),
       'correct_fraction_all_positions': result['correct'] / total,
       'correct_fraction_predicted_positions': result['correct'] / result['predicted'] if result['predicted'] else None,
       'global_yes_matches': data['scope']['psychdepth_states']['YES'],
       'limitations': ['Predicts saved model labels, not human truth or a new model run.',
                       'Cases share premises and prior exposure; the result is selected and descriptive.',
                       'Criterion-specific mode uses other cases, so it is not a new judge or a deployable quality score.',
                       'All four states remain distinct; mode ties cause abstention.']}
payload = (json.dumps(out, sort_keys=True, indent=2) + '\n').encode()
import sys
sys.stdout.buffer.write(payload)
