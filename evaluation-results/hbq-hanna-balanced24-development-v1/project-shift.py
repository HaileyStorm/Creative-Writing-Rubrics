"""Copy the verified aggregate-only fixed-shift analysis; no individual data."""
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

PIN = 'de4aeb4676101158bcc2c1065e4b5decc36a008b1063ab6cb5310c5cbf2b467e'

def main():
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python project-shift.py PRIVATE_AGGREGATE NEW_OUTPUT')
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError('Private aggregate hash differs')
    data = json.loads(raw)
    if (data['schema'], data['groups'], data['stories'], data['dimensions']) != ('hanna_balanced24_fixed_shift_v1', 24, 48, 6):
        raise ValueError('Panel differs')
    frac = lambda x: Fraction(x['numerator'], x['denominator'])
    means = data['mean_group_mae']
    for name, row in data['shifted_vs'].items():
        if row['wins'] + row['ties'] + row['losses'] != 24 or frac(row['shifted_minus_comparator']) != frac(means['shifted']) - frac(means[name]):
            raise ValueError('Comparison differs')
    result = {k:data[k] for k in ('schema','groups','stories','dimensions','rule','mean_group_mae','shifted_vs','upper_clipped_slots','scalar_slots','method','limits')}
    result['source_aggregate_sha256'] = PIN
    with Path(sys.argv[2]).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, sort_keys=True, indent=2, allow_nan=False)
        f.write('\n')

if __name__ == '__main__':
    main()
