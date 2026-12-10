"""Reproduce one-sided missing-outcome kappa bounds from aggregate counts."""
import argparse
from fractions import Fraction
from hashlib import sha256
import itertools
import json
from pathlib import Path

SOURCE = '16202540248a1dfd06f0188cf89c4d4ce4275b8c95d37497469ba867073ae8c7'
STATES = ('YES', 'NO', 'CANNOT_ASSESS', 'NOT_APPLICABLE')
KNOWN_EARLIER = (7, 1, 0, 0)
KNOWN_LATER = (8, 0, 0, 0)


def compositions(n):
    for a in range(n + 1):
        for b in range(n - a + 1):
            for c in range(n - a - b + 1):
                yield (a, b, c, n - a - b - c)


def analyze(raw):
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError('Matched aggregate hash differs')
    data = json.loads(raw)
    entries = data['four_state_transitions']
    table = {(x['left'], x['right']): x['count'] for x in entries}
    if (len(entries) != 16 or set(table) != set(itertools.product(STATES, repeat=2))
            or any(type(v) is not int or v < 0 for v in table.values())):
        raise ValueError('Unexpected transition inventory')
    left = tuple(sum(table[a, b] for b in STATES) for a in STATES)
    right = tuple(sum(table[a, b] for a in STATES) for b in STATES)
    agreement = sum(table[s, s] for s in STATES)
    if (left, right, agreement, data['missing_leaves']) != ((117, 8, 1, 13), (115, 8, 3, 13), 132, 16):
        raise ValueError('Unexpected matched scope')
    n = sum(left) + 16
    lower, upper, undefined = None, None, 0
    for missing_earlier, missing_later in itertools.product(compositions(8), repeat=2):
        rows = tuple(x + y + z for x, y, z in zip(left, KNOWN_EARLIER, missing_earlier))
        cols = tuple(x + y + z for x, y, z in zip(right, KNOWN_LATER, missing_later))
        dot = sum(a * b for a, b in zip(rows, cols))
        den = n * n - dot
        if not den:
            undefined += 1
            continue
        least = max(0, max(a + b - 8 for a, b in zip(KNOWN_EARLIER, missing_later)))
        least += max(0, max(a + b - 8 for a, b in zip(missing_earlier, KNOWN_LATER)))
        most = sum(min(a, b) for a, b in zip(KNOWN_EARLIER, missing_later))
        most += sum(min(a, b) for a, b in zip(missing_earlier, KNOWN_LATER))
        lo, hi = Fraction((agreement + least) * n - dot, den), Fraction((agreement + most) * n - dot, den)
        lower = lo if lower is None or lo < lower else lower
        upper = hi if upper is None or hi > upper else upper
    if lower is None or upper is None:
        raise ValueError('No defined completion')
    return {'matched': sum(left), 'planned': n, 'known_earlier': dict(zip(STATES, KNOWN_EARLIER)),
            'known_later': dict(zip(STATES, KNOWN_LATER)), 'margin_combinations': 165 ** 2,
            'undefined_combinations': undefined, 'lower_kappa': str(lower), 'upper_kappa': str(upper)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--matched', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(analyze(args.matched.read_bytes()), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
