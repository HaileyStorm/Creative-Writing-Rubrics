"""Experimental seven-question comprehensibility ranking projection.

This is a post-processing diagnostic for an existing score report. It does not
change the canonical score, establish confidence calibration, or authenticate
its input. See docs/benchmarking.md for evidence and limits.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import math
import sys
from pathlib import Path
from typing import Any, Mapping

from .core import HBQError
from .scoring_v2 import IMPORT_ADMISSION_POLICIES
from .strict_input import load_structured_input

POLICY = 'experimental_comprehensibility_confidence_v1'
COMPARE_POLICY = 'experimental_comprehensibility_common_assessed_v1'
PREFIX = 'core.coherence_and_comprehensibility.'
QUESTION_IDS = frozenset(PREFIX + suffix for suffix in (
    'sentence_meaning', 'referents', 'local_sequence', 'global_sequence',
    'transitions', 'intentional_difficulty', 'no_drift',
))


def _number(value: Any, label: str) -> Fraction:
    if type(value) not in (int, float) or (type(value) is float and not math.isfinite(value)):
        raise ValueError(f'{label} must be a finite number')
    return Fraction(str(value))


def _assessed(report: Mapping[str, Any]) -> tuple[dict[str, str], dict[str, tuple[Fraction, Fraction]]]:
    if report.get('status') != 'SCORED' or report.get('hard_gate_status') != 'VALID':
        raise ValueError('score report must be scored with valid hard gates')
    domains = report.get('domains')
    if not isinstance(domains, list):
        raise ValueError('score report domains are missing')
    matches = []
    for domain in domains:
        if not isinstance(domain, dict) or not isinstance(domain.get('questions'), list):
            raise ValueError('invalid score report domain')
        rows = [row for row in domain['questions'] if isinstance(row, dict)
                and isinstance(row.get('question_id'), str) and row['question_id'] in QUESTION_IDS]
        if rows:
            matches.append(rows)
    if len(matches) != 1 or len(matches[0]) != 7 or {q['question_id'] for q in matches[0]} != QUESTION_IDS:
        raise ValueError('seven comprehensibility questions must occur once in one domain')
    assessment = {}
    assessed = {}
    for row in matches[0]:
        state = row.get('verdict')
        if state in ('NOT_APPLICABLE', 'CANNOT_ASSESS'):
            assessment[row['question_id']] = state
            continue
        if state not in ('YES', 'NO'):
            raise ValueError('unsupported verdict')
        assessment[row['question_id']] = 'ASSESSED'
        confidence = _number(row.get('confidence'), 'confidence')
        weight = _number(row.get('weight'), 'weight')
        if not 0 <= confidence <= 1 or weight < 0:
            raise ValueError('confidence or weight outside supported range')
        assessed[row['question_id']] = weight, confidence if state == 'YES' else 1 - confidence
    return assessment, assessed


def project(report: Mapping[str, Any]) -> dict[str, Any]:
    """Project seven scored questions; caller must verify confidence provenance.

    Permissive scoring substitutes zero for omitted confidence. A NO at zero
    contributes one to this experimental feature, so missing input is not
    distinguishable from an explicitly supplied zero in the score report.
    """
    assessment, assessed = _assessed(report)
    numerator = sum((weight * value for weight, value in assessed.values()), Fraction())
    denominator = sum((weight for weight, _ in assessed.values()), Fraction())
    value = numerator / denominator if denominator else None
    return {
        'policy': POLICY,
        'projection': float(value) if value is not None else None,
        'projection_fraction': str(value) if value is not None else None,
        'assessed_questions': len(assessed),
        'total_questions': 7,
        'assessment_by_question': dict(sorted(assessment.items())),
        'limitations': ('Experimental relative ranking feature only; confidence is not calibrated. '
                        'Not a canonical score, probability, human judgment, or whole-work evaluation.'),
    }


def compare(left: Mapping[str, Any], right: Mapping[str, Any]) -> dict[str, Any]:
    """Compare two experimental projections on their common assessed questions.

    Both reports must pass the same validation as project(). The intersection
    must use equal per-question reported weights; unsupported comparisons do
    not produce scores or a direction. Callers must verify confidence and context.
    """
    left_assessment, left_assessed = _assessed(left)
    right_assessment, right_assessed = _assessed(right)
    shared = sorted(left_assessed.keys() & right_assessed.keys())
    mismatched = [qid for qid in shared if left_assessed[qid][0] != right_assessed[qid][0]]
    weight = None if mismatched else sum((left_assessed[qid][0] for qid in shared), Fraction())
    left_value = right_value = difference = None
    if mismatched:
        status = 'weight_mismatch'
    elif not shared:
        status = 'no_shared_assessed'
    elif not weight:
        status = 'zero_shared_weight'
    else:
        status = 'comparable'
        left_value = sum(left_assessed[qid][0] * left_assessed[qid][1] for qid in shared) / weight
        right_value = sum(left_assessed[qid][0] * right_assessed[qid][1] for qid in shared) / weight
        difference = left_value - right_value
    return {
        'policy': COMPARE_POLICY,
        'status': status,
        'shared_question_ids': shared,
        'shared_weight_fraction': str(weight) if weight is not None else None,
        'weight_mismatch_question_ids': mismatched,
        'assessment_by_question': {
            qid: {'left': left_assessment[qid], 'right': right_assessment[qid]}
            for qid in sorted(QUESTION_IDS)
        },
        'left_projection_fraction': str(left_value) if left_value is not None else None,
        'right_projection_fraction': str(right_value) if right_value is not None else None,
        'difference_fraction': str(difference) if difference is not None else None,
        'limitations': (
            'Pair-specific assessed subset; omitted questions can matter. '
            'Comparisons on different subsets need not be transitive. '
            'Confidence is uncalibrated and may have been defaulted to zero. '
            'This diagnostic does not establish human accuracy or change canonical scores.'
        ),
    }


def _warn_unverified_confidence(report: Mapping[str, Any], side: str = '') -> None:
    admission = report.get('import_admission')
    if not (isinstance(admission, Mapping)
            and admission.get('policy') in IMPORT_ADMISSION_POLICIES[1:]):
        # Every strict_import policy validates the verdict schema, including
        # confidence; validation_scope wording varies across policy versions.
        subject = f'the {side} report' if side else 'this report'
        print(f'warning: {subject} does not record strict verdict admission; missing confidence '
              'may have been defaulted to zero, and NO at zero contributes 1 to this projection. '
              'Check the original verdicts before interpreting it.', file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('score_report', type=Path, help='Existing CWR score report in JSON or YAML')
    parser.add_argument('--compare', type=Path, metavar='RIGHT',
                        help='Compare against another score report on the questions both assessed')
    args = parser.parse_args()
    try:
        report, source = load_structured_input(args.score_report)
        if not isinstance(report, Mapping):
            raise ValueError('score report must be an object')
        if args.compare is None:
            result = project(report)
            _warn_unverified_confidence(report)
            result['input_sha256'] = source['sha256']
        else:
            right, right_source = load_structured_input(args.compare)
            if not isinstance(right, Mapping):
                raise ValueError('right score report must be an object')
            result = compare(report, right)
            _warn_unverified_confidence(report, 'left')
            _warn_unverified_confidence(right, 'right')
            result['left_input_sha256'] = source['sha256']
            result['right_input_sha256'] = right_source['sha256']
        print(json.dumps(result, indent=2, allow_nan=False))
    except (HBQError, ValueError, OSError) as exc:
        parser.exit(2, f'error: {exc}\n')


if __name__ == '__main__':
    main()
