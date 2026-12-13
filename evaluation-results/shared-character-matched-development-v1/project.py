"""Project the saved private analysis to non-identifying aggregate counts."""
import hashlib
import json
from pathlib import Path
import sys

SOURCE_SHA = 'f4ad43f31d5db3d2293d67d365a2425c36eb07e7ac8e195f97c3ebc07326fa77'
raw = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
    raise ValueError('Private source aggregate differs')
d = json.loads(raw)
axes = {}
for name, result in d['axes'].items():
    pair = result['pairs']['all']
    axes[name] = {key: pair[key] for key in ('planned', 'missing_reference', 'reference_tie',
                                              'strict_reference', 'common', 'missing_prediction',
                                              'outcomes', 'pair_credit', 'paired_differences')}
primary = d['axes']['interestingness']['pairs']
result = {
    'policy': 'shared_character_matched_development_aggregate_v1',
    'planned_cases': d['planned_cases'], 'completed_cases': d['completed_cases'],
    'recorded_attempt_starts': d['recorded_attempt_starts'],
    'source_condition_counts': d['source_condition_counts'],
    'scorer_status_counts': d['scorer_status_counts'],
    'hard_gate_status_counts': d['hard_gate_status_counts'],
    'weighted_coverage_range': [d['weighted_coverage']['observed_min'], d['weighted_coverage']['observed_max']],
    'axes': axes,
    'interestingness_within': {k: primary['within']['pooled'][k] for k in ('planned', 'reference_tie', 'strict_reference', 'common', 'outcomes', 'pair_credit')},
    'interestingness_cross': {k: primary['cross']['pooled'][k] for k in ('planned', 'reference_tie', 'strict_reference', 'common', 'outcomes', 'pair_credit')},
    'ladder_interestingness': {k: d['optional_ladder']['interestingness']['all'][k] for k in ('common', 'outcomes', 'pair_credit', 'paired_differences')},
    'reference_rows': d['axes']['interestingness']['reference']['bound_rows'],
    'reader_identity_established': d['reference_repeat_ambiguity']['reader_identity_established'],
    'baseline_prediction_freeze_sha256': d['prediction_freeze_sha256'],
    'ladder_prediction_freeze_sha256': d['optional_ladder']['prediction_freeze_sha256'],
    'private_analysis_sha256': SOURCE_SHA,
}
output = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
if len(sys.argv) != 3:
    raise ValueError('Expected private aggregate and fresh output path')
with Path(sys.argv[2]).open('xb') as f:
    f.write(output)
print(hashlib.sha256(output).hexdigest())
