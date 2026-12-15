"""Leave-one-story-out sensitivity for already exposed coherence panels."""
import argparse
import json
from fractions import Fraction
from pathlib import Path
import analyze


def credit(counts):
    n = counts['strict_pairs']
    if not n:
        raise ValueError('no strict reference pairs')
    return Fraction(2 * counts['correct'] + counts['tie'], 2 * n)


def difference(rows, comparator):
    methods = analyze.score_group(rows)['methods']
    return credit(methods['direct_then_full']) - credit(methods[comparator])


def run(visual_root):
    analyze.V = visual_root.resolve(strict=True)
    cohorts = {
        'cohesentia': analyze.cohort('cohesentia'),
        'cohesentia_followup': analyze.followup(),
        'plotguided': analyze.cohort('plotguided'),
    }
    output = {}
    for name, rows in cohorts.items():
        output[name] = {}
        for comparator in ('direct', 'direct_then_longer'):
            variations = [difference(rows[:i] + rows[i+1:], comparator) for i in range(len(rows))]
            output[name][comparator] = {
                'observed_difference': float(difference(rows, comparator)),
                'leave_one_out_min': float(min(variations)),
                'leave_one_out_max': float(max(variations)),
                'positive': sum(x > 0 for x in variations),
                'negative': sum(x < 0 for x in variations),
                'zero': sum(x == 0 for x in variations),
                'stories': len(rows),
            }
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--visual-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = run(args.visual_root)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
