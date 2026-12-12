"""Post-hoc sensitivity and within-prompt agreement on already opened HANNA data.

Reads the ten selected, previously admitted cases and emits aggregates only.
No model call, individual reference output, missing-case substitution or training.
"""
from argparse import ArgumentParser, Namespace
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

MID_SHA = '028bcb0ecb1d5cf61b41f8a14cab17e728e20442caa11d1d22f8f58328d03de0'
PRIOR_SHA = 'fce311fab7e91e0abf7377bd8b431268d14e9a56d57056e78556c4391860e26d'
MID_RESULT_SHA = '5158c4760a0160c9d85368a74f8aab85cb1a1f7553bf054c6efa847f2221015d'


def pinned(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Required retained source differs')
    return raw


def rho(x, y):
    if len(x) != len(y) or len(x) < 2:
        raise ValueError('Paired groups required')
    def ranks(values):
        return [Fraction(sum(z < v for z in values)) + Fraction(sum(z == v for z in values) + 1, 2)
                for v in values]
    a, b = ranks(x), ranks(y)
    n = len(a)
    u = n * sum(z*z for z in a) - sum(a)**2
    v = n * sum(z*z for z in b) - sum(b)**2
    if not u or not v:
        return None
    return float(n * sum(i*j for i, j in zip(a, b)) - sum(a)*sum(b)) / math.sqrt(float(u*v))


def direction(value):
    return (value > 0) - (value < 0)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--midpoint-dir', type=Path, required=True,
                        help='Directory containing the pinned retained midpoint analysis')
    parser.add_argument('--output', type=Path, required=True,
                        help='New aggregate JSON file; existing files are never overwritten')
    args = parser.parse_args()
    MID = args.midpoint_dir.resolve()
    pinned(MID / 'midpoint.py', MID_SHA)
    pinned(MID / 'byte_spans.py', 'a403e8c8b902a100d03ee0802ee5a3be2c74d34e8cfc4d7525e298e684d244d8')
    sys.path.insert(0, str(MID))
    spec = importlib.util.spec_from_file_location('retained_midpoint', MID / 'midpoint.py')
    mid = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mid)
    captured, prior, items, paths, reference_pin = mid.preflight(
        Namespace(source_sha256=MID_SHA, references=mid.REFERENCE))
    if hashlib.sha256(mid.REPORT.read_bytes()).hexdigest() != PRIOR_SHA:
        raise ValueError('Prior group analysis differs')
    prior_mid = json.loads(pinned(MID / 'analysis-run-01/aggregate.json', MID_RESULT_SHA))
    models = {case: mid.model_scalars(captured.read(*p['score']), captured.read(*p['terminal']), items[case])
              for case, p in paths.items()}
    refs = mid.project_references(captured.read(mid.REFERENCE, reference_pin), items)
    current = mid.calculate(items, models, refs)
    if current['equal_dimension_aggregate_mae'] != prior_mid['equal_dimension_aggregate_mae']:
        raise ValueError('Previously saved midpoint results differ')
    groups = defaultdict(list)
    for case, item in items.items():
        groups[item['prompt_group_id']].append(case)
    keys = sorted(groups)
    if sorted(map(len, groups.values())) != [1, 1, 1, 1, 2, 2, 2]:
        raise ValueError('Expected seven-group geometry differs')
    def average(values):
        return sum(values, Fraction()) / len(values)
    grouped = {g: {'models': {a: average([models[c][a] for c in groups[g]]) for a in ('cwr', 'compact')},
                   'reference': {d: average([refs[c][d] for c in groups[g]]) for d in mid.DIMENSIONS}}
               for g in keys}
    output = {}
    for dim in mid.DIMENSIONS:
        row = {}
        for arm in ('cwr', 'compact'):
            def rank_on(selected):
                return rho([grouped[g]['models'][arm] for g in selected],
                           [grouped[g]['reference'][dim] for g in selected])
            full = rank_on(keys)
            saved = prior['dimensions'][dim]['equal_weight_group_means'][arm + '_spearman']
            if full is None or not math.isclose(full, saved, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError('Recomputed saved group rank differs')
            leave = [rank_on([g for g in keys if g != omitted]) for omitted in keys]
            defined = [x for x in leave if x is not None]
            tally = Counter()
            for cases in groups.values():
                if len(cases) != 2:
                    continue
                a, b = cases
                human = direction(refs[a][dim] - refs[b][dim])
                model = direction(models[a][arm] - models[b][arm])
                tally['human_ties' if not human else 'model_ties' if not model else
                      'agreements' if human == model else 'disagreements'] += 1
            row[arm] = {
                'full_group_spearman': round(full, 6),
                'leave_one_group_out': {
                    'defined': len(defined), 'undefined': len(leave) - len(defined),
                    'minimum': round(min(defined), 6) if defined else None,
                    'maximum': round(max(defined), 6) if defined else None,
                    'negative': sum(v < 0 for v in defined),
                    'zero': sum(v == 0 for v in defined),
                    'positive': sum(v > 0 for v in defined),
                },
                'within_prompt_pairs': {k: tally[k] for k in
                                        ('agreements', 'disagreements', 'model_ties', 'human_ties')},
            }
            if sum(row[arm]['within_prompt_pairs'].values()) != 3:
                raise ValueError('Within-prompt pair partition differs')
        output[dim] = row
    captured.stable()
    result = {
        'policy': 'hanna_matched10_rank_sensitivity_v1',
        'completed_stories': 10, 'completed_prompt_groups': 7,
        'groups_with_two_completed_stories': 3, 'human_dimensions': 6,
        'midpoint_source_sha256': MID_SHA, 'prior_analysis_sha256': PRIOR_SHA,
        'prior_midpoint_aggregate_sha256': MID_RESULT_SHA,
        'dimensions': output,
        'limitations': [
            'Exploratory previously exposed development data; two cases and one prompt group missing.',
            'Leave-one-group-out values are sensitivity descriptions, not confidence intervals.',
            'Only three within-prompt pairs; dimensions share works and raters and are not independent replications.',
            'Human ties are excluded from directional comparison; model ties remain explicit.',
            'Overall model scores differ in construct and prompt framing from human reference dimensions.',
            'Saved admission reused; no provider/backend authentication, causal conclusion or promotion follows.',
        ],
        'individual_values_or_ids_output': False, 'provider_contact': False,
    }
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8')
    with args.output.open('xb') as stream:
        stream.write(raw)
    print('Aggregate saved; SHA256 ' + hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    main()
