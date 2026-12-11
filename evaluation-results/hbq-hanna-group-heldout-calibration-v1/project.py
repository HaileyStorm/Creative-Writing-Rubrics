"""Reproduce the public projection from the retained aggregate, without source records."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--aggregate', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
raw = args.aggregate.read_bytes()
if hashlib.sha256(raw).hexdigest() != 'df1845a036ff805ba20b13318cd40c09ee2ec87bbc04a8cc59fbae75c5606831':
    raise ValueError('Aggregate hash mismatch')
data = json.loads(raw)
if data['groups'] != 24 or data['stories'] != 48 or sum(data['offset_vs_training_median'].values()) != 24:
    raise ValueError('Group accounting mismatch')
for method, value in data['mean_group_mae'].items():
    if abs(sum(row[method] for row in data['mean_group_mae_by_dimension'].values()) / 6 - value) > 1e-12:
        raise ValueError('Dimension accounting mismatch')
for row in data['within_group_direction'].values():
    if row['non_tied_reference_pairs'] != 118 or not row['prediction_ties'] / 2 <= row['credits'] <= 118 - row['prediction_ties'] / 2:
        raise ValueError('Pair accounting mismatch')
with args.output.open('xb') as stream:
    stream.write(raw)
