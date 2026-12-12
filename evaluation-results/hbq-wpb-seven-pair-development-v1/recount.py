"""Compare frozen WPB predictions with only the seven selected references."""
import hashlib
import json
import math
import os
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = None
TARGET_SHA = 'b87d3daf192879c0fdd429c7bfa670047a60ebe78ac26bb04ab4cb86e546a828'
PLAN_SHA = '55f04fd4456e128233bfa80965fdc690558deb6820c46dc3813468641bcf5dd7'
IDS = set()
FIELDS = {'cell_id', 'partition', 'category', 'source_row_sha256', 'preferred_side', 'chosen_score', 'rejected_score'}
UNRESOLVED = {'ORDER_DISCORDANT', 'CA_MIXED', 'CA_BOTH', 'MISSING_ONE', 'MISSING_BOTH'}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def bad_constant(_):
    raise ValueError('Nonfinite JSON number')


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError('Nonfinite JSON number')
    return number


def decode(raw):
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique,
                      parse_constant=bad_constant, parse_float=finite_float)


def string_end(raw, start):
    pos = start + 1
    while pos < len(raw):
        if raw[pos] == 92:
            pos += 2
        elif raw[pos] == 34:
            return pos + 1
        else:
            pos += 1
    raise ValueError('Unterminated JSON string')


def select_rows(raw, wanted):
    """Scan structure and IDs; decode full objects only for wanted IDs."""
    stack, selected = [], {}
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch == 34:
            end = string_end(raw, i)
            after = end
            while after < len(raw) and raw[after] in b' \t\r\n':
                after += 1
            if stack and stack[-1]['kind'] == 123 and after < len(raw) and raw[after] == 58:
                key = decode(raw[i:end])
                if key == 'cell_id':
                    value = after + 1
                    while value < len(raw) and raw[value] in b' \t\r\n':
                        value += 1
                    if value >= len(raw) or raw[value] != 34:
                        raise ValueError('Invalid cell identity')
                    value_end = string_end(raw, value)
                    identity = decode(raw[value:value_end])
                    if identity in wanted:
                        if stack[-1]['selected'] is not None:
                            raise ValueError('Repeated selected identity')
                        stack[-1]['selected'] = identity
                    i = value_end
                    continue
            i = end
            continue
        if ch in (123, 91):
            stack.append({'kind': ch, 'start': i, 'selected': None})
        elif ch in (125, 93):
            if not stack or stack[-1]['kind'] != (123 if ch == 125 else 91):
                raise ValueError('Unbalanced JSON structure')
            frame = stack.pop()
            identity = frame['selected']
            if identity is not None:
                row = decode(raw[frame['start']:i + 1])
                if (not isinstance(row, dict) or set(row) != FIELDS or
                        row['cell_id'] != identity or row['preferred_side'] not in ('A', 'B') or
                        identity in selected):
                    raise ValueError('Invalid selected reference')
                selected[identity] = row
        i += 1
    if stack or set(selected) != wanted:
        raise ValueError('Selected reference inventory differs')
    return selected


def validate_freeze(freeze):
    if (freeze.get('policy') != 'wpb_seven_pair_prediction_freeze_v1' or
            freeze.get('plan_sha256') != PLAN_SHA or freeze.get('planned_pairs') != 7 or
            freeze.get('completed_pairs') != 7 or freeze.get('human_targets_opened') is not False or
            freeze.get('reference_ratings_read') is not False):
        raise ValueError('Prediction freeze incomplete or incompatible')
    cases = freeze.get('cases')
    if not isinstance(cases, list) or len(cases) != 7 or {x['cell_id'] for x in cases} != IDS:
        raise ValueError('Prediction inventory differs')
    for case in cases:
        for key in ('baseline_direction', 'candidate_direction', 'length_direction'):
            if case[key] not in ('A', 'B', 'TIE', 'UNAVAILABLE'):
                raise ValueError('Unsupported prediction')
        if case['direct_orders']['status'] not in UNRESOLVED | {'ORIGINAL_A', 'ORIGINAL_B', 'TIE'}:
            raise ValueError('Unsupported direct comparison')


def credit(direction, preferred):
    if direction == 'UNAVAILABLE':
        return None
    if direction == 'TIE':
        return 0.5
    return 1.0 if direction == preferred else 0.0


def analyze(freeze, selected):
    validate_freeze(freeze)
    totals = {name: Counter() for name in ('baseline', 'candidate', 'length', 'direct')}
    dispositions, paired, report_status = Counter(), Counter(), Counter()
    for case in freeze['cases']:
        target = selected[case['cell_id']]
        if target['source_row_sha256'] != case['source_row_sha256']:
            raise ValueError('Reference source differs')
        status = case['direct_orders']['status']
        dispositions[status] += 1
        direct = {'ORIGINAL_A': 'A', 'ORIGINAL_B': 'B', 'TIE': 'TIE'}.get(status, 'UNAVAILABLE')
        directions = {'baseline': case['baseline_direction'], 'candidate': case['candidate_direction'],
                      'length': case['length_direction'], 'direct': direct}
        values = {name: credit(direction, target['preferred_side']) for name, direction in directions.items()}
        for name, value in values.items():
            totals[name][{None: 'unavailable', 0.0: 'loss', 0.5: 'tie', 1.0: 'win'}[value]] += 1
        a, b = values['baseline'], values['candidate']
        paired['unavailable' if a is None or b is None else 'better' if b > a else 'worse' if b < a else 'same'] += 1
        for side in ('a', 'b'):
            for name in ('baseline', 'candidate'):
                report = case['reports'][side][name]
                report_status[name + '/status/' + str(report['status'])] += 1
                report_status[name + '/hard_gate/' + str(report['hard_gate_status'])] += 1
    methods = {}
    for name, counts in totals.items():
        wins, ties, losses, missing = (counts[k] for k in ('win', 'tie', 'loss', 'unavailable'))
        available = wins + ties + losses
        points = wins + ties * 0.5
        methods[name] = {'wins': wins, 'losses': losses, 'ties': ties, 'unavailable': missing,
                         'available': available, 'observed_credit': points / available if available else None,
                         'full_panel_credit': points / 7 if missing == 0 else None,
                         'completion_bounds': [points / 7, (points + missing) / 7]}
    return {'policy': 'wpb_seven_reference_comparison_v1', 'planned_pairs': 7, 'methods': methods,
            'direct_order_dispositions': dict(dispositions), 'candidate_vs_baseline': dict(paired),
            'report_status_counts': dict(report_status),
            'limitations': ['Development sample: seven selected from 24, with prior source exposure; not independent confirmation.',
                            'Completion bounds describe missing outcomes, not confidence intervals.',
                            'Mixed author-note content occurs in two response pairs; human-view bytes are unverified.',
                            'Candidate and baseline use the same saved CWR verdict banks.',
                            'A prediction freeze does not itself establish original-handle joins or verify all CWR native receipts.']}



def main():
    import argparse
    parser = argparse.ArgumentParser(description='Recount seven WPB comparisons from private frozen inputs.')
    parser.add_argument('prediction_freeze', type=Path)
    parser.add_argument('reference_file', type=Path)
    args = parser.parse_args()
    frozen_raw = args.prediction_freeze.read_bytes()
    if hashlib.sha256(frozen_raw).hexdigest() != '352bf70a37d25b8b71d77c2dde25ca9e6114e2f813eafbf7baec8cbc5374e2c3':
        raise ValueError('Prediction freeze differs')
    freeze = decode(frozen_raw)
    IDS.update(case['cell_id'] for case in freeze['cases'])
    if len(IDS) != 7: raise ValueError('Prediction identities differ')
    validate_freeze(freeze)
    reference_raw = args.reference_file.read_bytes()
    if hashlib.sha256(reference_raw).hexdigest() != TARGET_SHA:
        raise ValueError('Reference file differs')
    result = analyze(freeze, select_rows(reference_raw, IDS))
    result.update(prediction_freeze_sha256=hashlib.sha256(frozen_raw).hexdigest(),
                  reference_file_sha256=TARGET_SHA, reference_records_decoded=7, provider_calls=0)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))

if __name__ == '__main__':
    main()
