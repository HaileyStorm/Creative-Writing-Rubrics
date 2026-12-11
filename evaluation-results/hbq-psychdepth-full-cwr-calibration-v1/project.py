"""Reproduce the published projection from its retained aggregate."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--aggregate', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
raw = args.aggregate.read_bytes()
if hashlib.sha256(raw).hexdigest() != '8ff3a998be19d35a37f18792cc1c62aabf8ab970841251fa16f69c1515b607d7':
    raise ValueError('Aggregate hash mismatch')
result = json.loads(raw)
if result['stories'] != 51 or result['premises'] != 10 or result['within_premise_pairs'] != 110 or sum(result['fitted_vs_train_mean_premises'].values()) != 10:
    raise ValueError('Cohort accounting mismatch')
for row in result['pairwise'].values():
    if not 0 <= row['prediction_ties'] <= 110 or not row['prediction_ties'] / 2 <= row['credits'] <= 110 - row['prediction_ties'] / 2:
        raise ValueError('Pair accounting mismatch')
with args.output.open('xb') as stream:
    stream.write(raw)
