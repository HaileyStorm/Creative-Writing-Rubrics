"""Check published aggregate arithmetic; no private input is included."""
from fractions import Fraction
import json
from pathlib import Path

d = json.loads((Path(__file__).parent/'aggregate.json').read_text())
n = d['opposite_direction_pairs']
assert n == 26 and d['common_strict_pairs'] == 63
outcomes = d['opposite_direction_outcomes']
for counts in outcomes.values():
    assert sum(counts[k] for k in ('matches','ties','opposes')) == n
credit = {k: Fraction(2*v['matches']+v['ties'],2*n) for k,v in outcomes.items()}
assert credit['cwr'] == Fraction(18,26)
assert credit['words'] == Fraction(8,26)
assert credit['direct'] == Fraction(14,26)
loo = d['leave_one_story_out']
assert loo['replicates'] == d['selected_stories'] == 12
assert sum(loo[k] for k in ('positive','zero','negative')) == 12
assert loo['positive'] == 12 and Fraction(loo['difference_range'][0]) > 0
print('Opposite-direction pair credits:', {k:str(v) for k,v in credit.items()})
print('Reported leave-one-story difference range:', *loo['difference_range'])
