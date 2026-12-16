"""Project the no-authorship-frame imagery means only after prediction replay."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import io
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLAN = '88f9e297dd73c5f2964e728abd4897695758d77471c726169c4558b6e21f4198'
SOURCE = '4c0442ace467845c06633d36e9b7f1afc55a6985e3e978d59005b902521d70de'
FREEZER = 'ebc20dfb7fb9664b26b7ded3bb83f552f126d97b03a65ea16105191036818e0c'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prediction-sha256', required=True)
    args = parser.parse_args()
    raw = (ROOT / 'predictions-v1.private.json').read_bytes()
    if sha(raw) != args.prediction_sha256:
        raise ValueError('Prediction freeze changed')
    freeze = json.loads(raw)
    if (freeze.get('policy') != 'porter_machery_imagery_predictions_v1'
            or freeze.get('plan_sha256') != PLAN or freeze.get('freezer_sha256') != FREEZER
            or freeze.get('reference_values_interpreted') is not False
            or freeze.get('replayed_native_receipts') != 20 or len(freeze.get('rows', [])) != 10
            or {r['ordinal'] for r in freeze['rows']} != set(range(1, 11))):
        raise ValueError('Complete replayed prediction freeze required')
    if sha((ROOT / 'freeze_predictions_v1.py').read_bytes()) != FREEZER:
        raise ValueError('Freezer source changed')
    if sha((ROOT / 'original-join.json').read_bytes()) != freeze['join_sha256']:
        raise ValueError('Original join evidence changed')
    source = (ROOT / 'assessment-data.csv').read_bytes()
    if sha(source) != SOURCE:
        raise ValueError('Source bytes changed')
    records = []
    for row in csv.DictReader(io.StringIO(source.decode('utf-8-sig'), newline='')):
        if row['condition'].strip() == 'nothing':
            records.append((row['ResponseId'], row['poem_ID'].strip(), row['imagery'].strip()))
    keys = Counter((person, poem) for person, poem, _ in records)
    people = {person for person, _, _ in records}
    if len(records) != 2300 or len(people) != 230 or {p for _, p, _ in records} != {str(i) for i in range(1, 11)}:
        raise ValueError('Reference dimensions differ')
    values, invalid = defaultdict(list), Counter()
    duplicate_rows = 0
    for person, poem, text in records:
        if keys[(person, poem)] != 1:
            duplicate_rows += 1
            continue
        try:
            score = Fraction(text)
            if score.denominator != 1 or not 1 <= score <= 7:
                raise ValueError('Invalid scale value')
        except (ValueError, ZeroDivisionError):
            invalid[int(poem)] += 1
            continue
        values[int(poem)].append(score.numerator)
    rows = []
    for item in range(1, 11):
        scores = values[item]
        rows.append({'ordinal': item, 'valid_singleton_ratings': len(scores),
                     'invalid_singleton_ratings': invalid[item],
                     'imagery_mean': str(Fraction(sum(scores), len(scores))) if scores else None})
    output = {'policy': 'porter_machery_no_label_imagery_reference_v1', 'source_sha256': SOURCE,
              'prediction_sha256': args.prediction_sha256, 'projector_sha256': sha(Path(__file__).read_bytes()),
              'condition': 'nothing', 'readers': len(people), 'duplicate_rows_excluded': duplicate_rows,
              'missing_keys': 230 * 10 - len(keys), 'rows': rows,
              'participant_ids_output': False, 'individual_ratings_output': False}
    result = (json.dumps(output, indent=2, sort_keys=True) + '\n').encode()
    with (ROOT / 'reference-v1.private.json').open('xb') as f:
        f.write(result)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({'reference_sha256': sha(result), 'poems': len(rows),
                      'with_valid_mean': sum(r['imagery_mean'] is not None for r in rows)}))


if __name__ == '__main__':
    main()
