"""Check aggregate sensitivity arithmetic without private source data."""
from fractions import Fraction
import json
from pathlib import Path

d = json.loads((Path(__file__).parent / 'aggregate.json').read_text())
for label, record in d['leave_one_condition_out'].items():
    value = Fraction(record['cwr']['fraction']) - Fraction(record['direct']['fraction'])
    if value != Fraction(record['difference']['fraction']):
        raise ValueError('Condition difference mismatch')
    print(f'{label}: CWR minus direct = {value}')
values = d['leave_one_story_out']
if sum(values[k] for k in ('positive', 'zero', 'negative')) != values['replicates']:
    raise ValueError('Leave-one-story disposition mismatch')
print('Leave-one-story range:', values['difference_min']['fraction'], 'to', values['difference_max']['fraction'])
