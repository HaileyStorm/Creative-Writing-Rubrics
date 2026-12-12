"""Link saved candidate activity to an existing reader comparison; no ratings read."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit('Usage: python link.py <psychdepth-practical-directory>')
root = Path(sys.argv[1])

def read(path, sha):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError('Changed input: ' + path.name)
    return raw

manifest_raw = read(root / 'verified-predictions/manifest-known-through-061.json', '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3')
ladder = json.loads(read(root / 'ladder-activity-v1.json', '825b194d4ecc271bcf4c15e7d63766383f19d27e4a29f5f801a5f48446fd7407'))
lexical = json.loads(read(root / 'lexical-controls-v1.json', '1259ae717be6af491430a90d83a5f7881bd1e5f065b994ba65aa6e10cf460d15'))
read(root / 'ladder_activity_v1.py', '6aa9264ca9fe057a1fddbcbda3ba6f64193e103b0c913ad71fafb671e70302da')
read(root / 'lexical_controls_v1.py', '44d6e464d50e93357b5683bd8b2a5d52a2ba6bbea90d6dcd9237021a0364b075')
entries = [row for row in json.loads(manifest_raw)['records'] if row['case'] >= 5]
if len(entries) != 51 or len({row['case'] for row in entries}) != 51:
    raise ValueError('Unexpected matched case inventory')
counts = ladder['counts']
if (counts['cases'] != 51 or counts['cases_with_projection'] != 0 or
        counts['cases_with_changed_final_score'] != 0 or counts['cases_with_changed_status'] != 0 or
        lexical['completed_stories'] != 51 or lexical['same_premise_pairs'] != 110 or lexical['reader_slots'] != 550):
    raise ValueError('Saved analysis scope differs')
for entry in entries:
    number = entry['case']
    record_raw = read(root / f'verified-predictions/case-{number:03d}.json', entry['sha256'])
    if len(record_raw) != entry['bytes']:
        raise ValueError('Prediction size differs')
    record = json.loads(record_raw)
    score = json.loads(read(root / f'case-{number:03d}/cwr-run/score.json', record['cwr_local_replay']['score_sha256']))
    if score['status'] != 'SCORED' or Decimal(record['cwr']) != Decimal(str(score['final_score']['observed'])):
        raise ValueError('Reader-analysis score differs from replayed score')

base = lexical['methods']['cwr']
result = {'policy': 'psychdepth_ladder_reader_link_v1', 'stories': 51, 'same_premise_pairs': 110,
          'reader_pair_slots': 550, 'candidate_score_changes': 0,
          'baseline_and_candidate': {'equal_premise_pair_credit': base['equal_premise_credit'],
                                     'pooled_pair_reader_credit': base['pooled_pair_reader_credit'],
                                     'pooled_spearman_against_reader_mean': base['pooled_spearman_against_reader_mean']},
          'source_manifest_sha256': hashlib.sha256(manifest_raw).hexdigest(),
          'interpretation': 'Derived from the same saved 51 score values and the prior zero-change candidate replay, not a new reference analysis. Selected, previously exposed development cases; readers and premises recur. Current-runtime projection is not historical candidate execution or independent confirmation.'}
print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
