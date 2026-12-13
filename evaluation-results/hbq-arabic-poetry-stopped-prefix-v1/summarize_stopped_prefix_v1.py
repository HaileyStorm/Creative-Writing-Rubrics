"""Summarize the retained Arabic poetry pilot prefix without emitting individual records."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import statistics

PLAN_SHA = '093a9d99febbdf334b7c6c9e06866458dd2d195eb7006a3483cd54cb17a3f9c1'
HELD_SHA = '6e7231b371d64b627fc05bbd0339f24a7567f122c24d4b6d7ffee92501446bf3'
ANALYSIS_SHA = '54ad8f69899620ea51621a70a2bffb873177a6c1779ad718690912b128c20d8c'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError('Saved input differs: ' + path.name)
    return raw


def score_number(value, low, high):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError('Invalid saved numeric value')
    return float(value)


def scalar_summary(values, low, high):
    normalized = [(v-low)*100/(high-low) for v in values]
    counts = Counter(values)
    return {'scale': [low, high], 'available': len(values), 'minimum': min(values), 'maximum': max(values),
            'distinct_values': len(counts), 'tied_pairs': sum(n*(n-1)//2 for n in counts.values()),
            'at_floor': sum(v == low for v in values), 'at_ceiling': sum(v == high for v in values),
            'near_floor_le_10_percent': sum(v <= 10 for v in normalized),
            'near_ceiling_ge_90_percent': sum(v >= 90 for v in normalized),
            'mean': statistics.mean(values)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True, help='local retained pilot root')
    parser.add_argument('--output', type=Path, required=True, help='new aggregate JSON')
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    plan = json.loads(read(root/'pilot-v2'/'plan.json', PLAN_SHA))
    held = json.loads(read(root/'live-pilot-v3'/'held.json', HELD_SHA))
    analysis = json.loads(read(root/'pilot-analysis-v6.json', ANALYSIS_SHA))
    if (held['completed'] != 10 or held['automatic_resend'] is not False or
            analysis['end_record_sha256'] != HELD_SHA or analysis['plan_sha256'] != PLAN_SHA or
            analysis['completed_cases'] != 10 or analysis['planned_cases'] != 25):
        raise ValueError('Held prefix or analysis differs')
    cwr, aa, coverage, widths = [], [], [], []
    cwr_states, aa_states, gates = Counter(), Counter(), Counter()
    groups = set()
    for row in plan['cases']:
        case = root/'live-pilot-v3'/row['case']
        record = case/'completed.json'
        if not record.is_file():
            continue
        done = json.loads(record.read_bytes())
        if done['case'] != row['case'] or done['cwr_verdicts'] != 95:
            raise ValueError('Completed identity differs')
        score = json.loads(read(case/'cwr'/'score.json', done['cwr_score_sha256']))
        read(case/'cwr'/'verdicts.jsonl', done['cwr_verdicts_sha256'])
        admission = json.loads(read(case/'aa'/'admission.json', done['aa_admission_sha256']))
        response = read(case/'aa'/'response.original.json', done['response_sha256'])
        if (score['status'] != done['cwr_status'] or admission['assessment_status'] != done['aa_status'] or
                admission['raw_response_sha256'] != digest(response)):
            raise ValueError('Saved result binding differs')
        cwr_states[score['status']] += 1
        aa_states[done['aa_status']] += 1
        gates[score['hard_gate_status']] += 1
        groups.add(row['prompt_group'])
        if score['status'] == 'SCORED':
            cwr.append(score_number(score['final_score']['observed'], 0, 100))
            coverage.append(score_number(score['coverage'], 0, 1))
            low = score_number(score['final_score']['lower'], 0, 100)
            high = score_number(score['final_score']['upper'], 0, 100)
            if low > high:
                raise ValueError('Inverted saved score bounds')
            widths.append(high-low)
        if done['aa_status'] == 'SCORED':
            aa.append(score_number(admission['response']['result']['score'], 1, 7))
    if len(cwr) != 10 or len(aa) != 10 or len(groups) != 2:
        raise ValueError('Unexpected completed prefix')
    matched = {}
    for key, value in analysis['matched_comparisons'].items():
        matched[key] = {'common_cases': value['common_cases'],
                        'within_prompt_planned_pairs': value['within_prompt_planned_pairs'],
                        'pair_status': value['pair_status'],
                        'strict_reference_pair_credit': value['strict_reference_pair_credit'],
                        'equal_prompt_strict_pair_credit': value['equal_prompt_strict_pair_credit']}
    result = {'policy': 'arabic_poetry_stopped_prefix_aggregate_v1',
              'inputs': {'plan_sha256': PLAN_SHA, 'held_sha256': HELD_SHA, 'analysis_sha256': ANALYSIS_SHA},
              'scope': {'planned_cases': 25, 'completed_cases': 10, 'incomplete_cases': 15,
                        'planned_prompt_groups': 5, 'completed_prompt_groups': len(groups),
                        'readers': 2, 'rater_axes': ['overall', 'quality']},
              'cwr_status_counts': dict(cwr_states), 'cwr_hard_gate_counts': dict(gates),
              'comparator_status_counts': dict(aa_states),
              'cwr_scalar': scalar_summary(cwr, 0, 100), 'comparator_scalar': scalar_summary(aa, 1, 7),
              'cwr_saved_coverage': {'minimum': min(coverage), 'maximum': max(coverage), 'mean': statistics.mean(coverage)},
              'cwr_saved_bound_width_points': {'minimum': min(widths), 'maximum': max(widths), 'mean': statistics.mean(widths)},
              'matched_comparisons': matched,
              'limitations': ['Stopped, sequential development prefix; 15 of 25 cases and three of five prompt groups are missing.',
                              'Two reader identifiers are not independently authenticated people; cases and pairs are dependent.',
                              'CWR and comparator ran sequentially under different methods; no causal superiority or population inference follows.',
                              'Bounds are scorer assessment bounds, not confidence intervals or guaranteed completion envelopes.',
                              'Saved hash bindings do not independently authenticate native provider, human presentation, execution or remote settlement.',
                              'Original partial request remains held with no resend; no new judgments or reference labels are created.']}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'sha256': digest(raw), 'scope': result['scope'], 'cwr_scalar': result['cwr_scalar'],
                      'comparator_scalar': result['comparator_scalar']}, sort_keys=True))


if __name__ == '__main__':
    main()
