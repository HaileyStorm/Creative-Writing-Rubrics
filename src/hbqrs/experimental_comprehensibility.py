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
PREFIX = 'core.coherence_and_comprehensibility.'
QUESTION_IDS = frozenset(PREFIX + suffix for suffix in (
    'sentence_meaning', 'referents', 'local_sequence', 'global_sequence',
    'transitions', 'intentional_difficulty', 'no_drift',
))


def _number(value: Any, label: str) -> Fraction:
    if type(value) not in (int, float) or (type(value) is float and not math.isfinite(value)):
        raise ValueError(f'{label} must be a finite number')
    return Fraction(str(value))


def project(report: Mapping[str, Any]) -> dict[str, Any]:
    """Project seven scored questions; caller must verify confidence provenance.

    Permissive scoring substitutes zero for omitted confidence. A NO at zero
    contributes one to this experimental feature, so missing input is not
    distinguishable from an explicitly supplied zero in the score report.
    """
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
    numerator = denominator = Fraction()
    assessed = 0
    assessment = {}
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
        numerator += weight * (confidence if state == 'YES' else 1 - confidence)
        denominator += weight
        assessed += 1
    value = numerator / denominator if denominator else None
    return {
        'policy': POLICY,
        'projection': float(value) if value is not None else None,
        'projection_fraction': str(value) if value is not None else None,
        'assessed_questions': assessed,
        'total_questions': 7,
        'assessment_by_question': dict(sorted(assessment.items())),
        'limitations': ('Experimental relative ranking feature only; confidence is not calibrated. '
                        'Not a canonical score, probability, human judgment, or whole-work evaluation.'),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('score_report', type=Path, help='Existing CWR score report in JSON or YAML')
    args = parser.parse_args()
    try:
        report, source = load_structured_input(args.score_report)
        if not isinstance(report, Mapping):
            raise ValueError('score report must be an object')
        result = project(report)
        admission = report.get('import_admission')
        if not (isinstance(admission, Mapping)
                and admission.get('policy') in IMPORT_ADMISSION_POLICIES[1:]
                and admission.get('validation_scope') == 'structure_and_declared_evidence_only'):
            print('warning: this report does not record strict verdict admission; missing confidence '
                  'may have been defaulted to zero, and NO at zero contributes 1 to this projection. '
                  'Check the original verdicts before interpreting it.', file=sys.stderr)
        result['input_sha256'] = source['sha256']
        print(json.dumps(result, indent=2, allow_nan=False))
    except (HBQError, ValueError, OSError) as exc:
        parser.exit(2, f'error: {exc}\n')


if __name__ == '__main__':
    main()
