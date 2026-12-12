"""Three-reader variant of the normalized paired analysis.

The caller must establish that the study assigned at most three readers per
case and must identify duplicate readers before treating ballots as votes.
"""
from compare_normalized_v3 import analyze as analyze_v3


def analyze(cases):
    """Reject case records exceeding the three assigned reader slots."""
    if isinstance(cases, list):
        for case in cases:
            if isinstance(case, dict) and isinstance(case.get('ballots'), list):
                if len(case['ballots']) > 3:
                    raise ValueError('More ballots than three assigned reader slots')
    result = analyze_v3(cases)
    result['policy'] = 'literarytaste_three_reader_comparison_v4'
    result['limitations'].append(
        'At most three ballot records per case is enforced; reader identity, '
        'duplicate voters and the number of actual assignments are not verified.'
    )
    return result
