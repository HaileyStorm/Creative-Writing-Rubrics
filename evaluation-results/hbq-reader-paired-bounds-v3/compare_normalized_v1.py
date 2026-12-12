"""Aggregate already-normalized excerpt predictions and reader ballots.

This pure function does not read sources, establish reference provenance, verify a
prediction freeze, or interpret the as-yet-uninspected annotation encoding. A future
source adapter must do those things before calling it. A/B values here must already
be mapped to each frozen case's A/B sides.
"""
from collections import Counter
from fractions import Fraction

METHODS = ('baseline', 'candidate', 'direct', 'length')
DIRECTIONS = {'A', 'B', 'TIE', 'UNAVAILABLE'}
DIRECT = {'ORIGINAL_A': 'A', 'ORIGINAL_B': 'B', 'TIE': 'TIE',
          'ORDER_DISCORDANT': 'UNAVAILABLE', 'CA_MIXED': 'UNAVAILABLE',
          'CA_BOTH': 'UNAVAILABLE', 'MISSING_ONE': 'UNAVAILABLE',
          'MISSING_BOTH': 'UNAVAILABLE'}
BALLOTS = {'A', 'B', 'UNSURE', 'INVALID', 'MISSING'}


def _fraction(numerator, denominator):
    return float(numerator / denominator) if denominator else None


def _credit(direction, reference):
    if direction == 'UNAVAILABLE':
        return None
    return Fraction(1, 2) if direction == 'TIE' else Fraction(direction == reference)


def _summarize(rows):
    """Rows contain only normalized case-level records, not source labels."""
    total = len(rows)
    methods = {}
    for method in METHODS:
        credits = [row['majority_credit'][method] for row in rows]
        available = [value for value in credits if value is not None]
        points = sum(available, Fraction())
        missing = total - len(available)
        ballot_values = [value for row in rows for value in row['ballot_credit'][method]]
        methods[method] = {
            'available_pairs': len(available), 'unavailable_pairs': missing,
            'majority_credit': _fraction(points, len(available)),
            'completion_bounds': [_fraction(points, total), _fraction(points + missing, total)],
            'binary_ballots_compared': len(ballot_values),
            'ballot_credit': _fraction(sum(ballot_values, Fraction()), len(ballot_values)),
        }
    paired = Counter()
    for row in rows:
        a, b = row['majority_credit']['baseline'], row['majority_credit']['candidate']
        if a is None or b is None:
            paired['unavailable'] += 1
        else:
            paired['candidate_better' if b > a else 'baseline_better' if a > b else 'equal'] += 1
    return {'planned_pairs': total, 'methods': methods, 'paired_baseline_candidate': dict(paired)}


def analyze(cases):
    """Return aggregate-only analysis of an already-bound, normalized panel.

    Each case requires a unique string case ID, a nonempty source-set string,
    three frozen directions, a reconciled direct-order status, and a list of
    normalized reader ballots. MISSING is only for a known absent ballot; this
    function does not assume how many readers should have answered.
    """
    if type(cases) is not list or not cases:
        raise ValueError('A nonempty case list is required')
    rows, seen, reference_counts, ballot_counts, direct_counts = [], set(), Counter(), Counter(), Counter()
    for case in cases:
        if type(case) is not dict:
            raise ValueError('Invalid case')
        identity, source_set = case.get('case'), case.get('source_set')
        if type(identity) is not str or not identity or identity in seen:
            raise ValueError('Invalid or duplicate case identity')
        if type(source_set) is not str or not source_set:
            raise ValueError('Invalid source set')
        seen.add(identity)
        directions = {name: case.get(name + '_direction') for name in ('baseline', 'candidate', 'length')}
        if any(type(value) is not str or value not in DIRECTIONS for value in directions.values()):
            raise ValueError('Invalid prediction direction')
        status = case.get('direct_status')
        if type(status) is not str or status not in DIRECT:
            raise ValueError('Invalid direct-order status')
        direct_counts[status] += 1
        directions['direct'] = DIRECT[status]
        ballots = case.get('ballots')
        if type(ballots) is not list or any(type(v) is not str or v not in BALLOTS for v in ballots):
            raise ValueError('Invalid normalized ballots')
        counts = Counter(ballots)
        ballot_counts.update(counts)
        a, b = counts['A'], counts['B']
        reference = 'A' if a >= 2 and a > b else 'B' if b >= 2 and b > a else None
        reference_counts['resolved' if reference else 'unresolved'] += 1
        majority_credit = {name: _credit(value, reference) if reference else None
                           for name, value in directions.items()}
        binary = [v for v in ballots if v in ('A', 'B')]
        ballot_credit = {name: [_credit(value, v) for v in binary] if value != 'UNAVAILABLE' else []
                         for name, value in directions.items()}
        rows.append({'source_set': source_set, 'majority_credit': majority_credit,
                     'ballot_credit': ballot_credit})
    sets = sorted({row['source_set'] for row in rows})
    return {
        'policy': 'literarytaste_normalized_comparison_v1',
        'overall': _summarize(rows),
        'reference_majority': dict(reference_counts), 'ballots': dict(ballot_counts),
        'direct_order_status': dict(direct_counts),
        'by_source_set': {s: _summarize([r for r in rows if r['source_set'] == s]) for s in sets},
        'leave_one_source_set_out': {s: _summarize([r for r in rows if r['source_set'] != s]) for s in sets},
        'limitations': [
            'Normalized inputs must first be bound to the frozen predictions and validated source encoding.',
            'Source-set membership does not establish reader identity or independent reader groups.',
            'Completion bounds are worst/best accounting for unavailable pairs, not confidence intervals.',
            'Reader preferences for excerpts are not expert ratings or human validation of the rubric.',
        ],
    }