"""Independently recount pair partitions from the frozen private projections."""
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--predictions', type=Path, required=True)
p.add_argument('--reference', type=Path, required=True)
p.add_argument('--aggregate', type=Path, required=True)
a = p.parse_args()
pred_raw, ref_raw, result_raw = (p.read_bytes() for p in (a.predictions, a.reference, a.aggregate))
pred, ref, result = (json.loads(x) for x in (pred_raw, ref_raw, result_raw))
assert hashlib.sha256(pred_raw).hexdigest() == result['prediction_sha256']
assert hashlib.sha256(ref_raw).hexdigest() == result['reference_sha256']
reference = {r['ordinal']: r for r in ref['rows']}
assert len(reference) == len(pred['rows']) == 10
assert all(r['valid_singleton_ratings'] == 230 for r in reference.values())
rows = []
for row in pred['rows']:
    value = reference[row['ordinal']]['imagery_mean']
    if value is not None and row['cwr']['canonical'] is not None and row['direct'] is not None:
        rows.append((Fraction(value), Fraction(str(row['cwr']['canonical'])), row['direct'], row['words']))
assert len(rows) == result['matched_poems']
for index, name in enumerate(('cwr', 'direct', 'words'), 1):
    agree = oppose = tie = human_tie = 0
    for left, right in itertools.combinations(rows, 2):
        human_delta, model_delta = left[0] - right[0], left[index] - right[index]
        if not human_delta:
            human_tie += 1
        elif not model_delta:
            tie += 1
        elif human_delta * model_delta > 0:
            agree += 1
        else:
            oppose += 1
    actual = result['methods_common_pairs'][name]
    assert (agree, oppose, tie, human_tie) == (actual['agree'], actual['oppose'], actual['tie'], actual['reference_ties'])
    assert agree + oppose + tie == actual['strict_pairs']
    assert abs(float(Fraction(2 * agree + tie, 2 * (agree + oppose + tie))) - actual['credit']) < 1e-12
print(json.dumps({'matched': len(rows), 'strict_pairs': 45, 'all_methods_reconciled': True}))
