"""Check arithmetic in the published Shared-Character clarity comparison."""
from fractions import Fraction

rows = {
    'direct': (41, 19, 5, Fraction(101, 130)),
    'direct_then_full': (52, 0, 13, Fraction(4, 5)),
    'direct_then_seven': (54, 0, 11, Fraction(54, 65)),
    'direct_then_longer': (52, 0, 13, Fraction(4, 5)),
    'full': (48, 0, 17, Fraction(48, 65)),
    'seven': (51, 0, 14, Fraction(51, 65)),
    'longer': (36, 4, 25, Fraction(38, 65)),
}
for name, (correct, tie, opposite, expected) in rows.items():
    if correct + tie + opposite != 65 or Fraction(2 * correct + tie, 130) != expected:
        raise ValueError(name)
print('All seven 65-pair partitions and half-tie credits match.')
