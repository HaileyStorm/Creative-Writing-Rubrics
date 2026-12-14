"""Summarize source-bound Next Chapter comparisons without emitting case scores."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
from random import Random

from project_references_v1 import ROOT, ORIGINAL, POLICIES, SCALAR, PINS, checked_freeze, pinned, require, selected_rows, sha, write_new

POPS = ('crowdsource', 'inhouse')
KEYS = ('canonical', 'confidence_projection', 'direct', 'shorter_word_count', 'all_tie')
IDENTITY = ('ordinal', 'population', 'context_ordinal', 'case_id', 'condition_sha256', 'story_sha256')
SCORE_RANGES = {'canonical': (0, 100), 'confidence_projection': (0, 1), 'direct': (1, 5),
                'human_coherence': (1, 5)}
SEED = 20261214
DRAWS = 2000


def rank(left, right):
    return (left > right) - (left < right)


def number(value):
    return None if value is None else round(float(value), 8)


def numeric(value):
    return None if value is None else Fraction(str(value))


def describe(rows, field):
    values = [row[field] for row in rows if row[field] is not None]
    low, high = SCORE_RANGES[field]
    answer = {'n': len(values), 'missing': len(rows)-len(values), 'floor': low, 'ceiling': high,
              'floor_count': values.count(low), 'ceiling_count': values.count(high)}
    if values:
        n = len(values)
        bins = [0] * 5
        for value in values:
            bins[min(4, int((value-low)*5/(high-low)))] += 1
        answer.update(mean=number(sum(values)/n) if n >= 3 else None,
                      equal_width_bin_counts=bins,
                      floor_rate=number(Fraction(values.count(low), n)),
                      ceiling_rate=number(Fraction(values.count(high), n)))
    return answer


def pair_interval(contexts, left, right=None):
    if not contexts:
        return None
    delta = [row[left] - (0 if right is None else row[right]) for row in contexts]
    rng = Random(SEED)
    n = len(delta)
    draws = sorted(sum(delta[rng.randrange(n)] for _ in range(n))/n for _ in range(DRAWS))
    return [number(draws[49]), number(draws[1949])]


def summarize(groups, expected_width):
    all_rows = [row for group in groups for row in group]
    context_means = []
    eligible_contexts = pair_count = strict = human_ties = common_n = 0
    details = []
    totals = {key: Counter(correct=0, model_tie=0, reversal=0) for key in KEYS}
    for group in groups:
        require(len(group) == expected_width, 'Context width differs from frozen plan')
        common = [row for row in group if all(row[k] is not None for k in (*KEYS, 'human_coherence'))]
        counts = {key: Counter(correct=0, model_tie=0, reversal=0) for key in KEYS}
        credit = {k: Fraction(0) for k in KEYS}
        pairs = ties = n = 0
        for a, b in combinations(common, 2):
            h = rank(a['human_coherence'], b['human_coherence'])
            pairs += 1
            if not h:
                ties += 1
                continue
            n += 1
            for key in KEYS:
                m = rank(a[key], b[key])
                if m == h:
                    counts[key]['correct'] += 1
                    credit[key] += 1
                elif not m:
                    counts[key]['model_tie'] += 1
                    credit[key] += Fraction(1, 2)
                else:
                    counts[key]['reversal'] += 1
        mean = None if not n else {k: credit[k]/n for k in KEYS}
        if mean is not None:
            context_means.append(mean)
        for key in KEYS:
            totals[key].update(counts[key])
        eligible_contexts += int(len(common) >= 3 and n > 0)
        pair_count += pairs
        strict += n
        human_ties += ties
        common_n += len(common)
        details.append({'context_ordinal': group[0]['context_ordinal'], 'common_cases': len(common),
                        'shared_pairs_including_human_ties': pairs, 'human_ties': ties, 'strict_pairs': n,
                        'methods': {k: {**dict(counts[k]), 'mean_credit': None if mean is None else number(mean[k])}
                                    for k in KEYS}})
    means = {k: (sum(row[k] for row in context_means)/len(context_means) if context_means else None) for k in KEYS}
    candidate_vs = {}
    for k in ('canonical', 'direct'):
        value = means['confidence_projection']
        candidate_vs[k] = {
            'difference': None if value is None else number(value - means[k]),
            'paired_context_bootstrap_95_percent': pair_interval(context_means, 'confidence_projection', k),
        }
    passes = (eligible_contexts >= 10 and means['confidence_projection'] is not None
              and means['confidence_projection'] - means['canonical'] >= Fraction('0.05')
              and means['confidence_projection'] - means['direct'] >= Fraction('-0.03'))
    return {'planned_contexts': len(groups), 'planned_cases': len(all_rows),
            'possible_pairs_before_exclusions': len(groups)*expected_width*(expected_width-1)//2,
            'common_cases': common_n, 'shared_pairs_including_human_ties': pair_count,
            'human_ties': human_ties, 'strict_pairs': strict,
            'evaluable_contexts': len(context_means), 'contexts_meeting_screen_coverage': eligible_contexts,
            'excluded_cases_missing_any': len(all_rows)-common_n,
            'case_dispositions': dict(Counter(row['prediction_state'] for row in all_rows)),
            'reference_dispositions': dict(Counter(row['reference_state'] for row in all_rows)),
            'attempts_allocated': {
                'cwr': sum(row['cwr_allocated'] for row in all_rows),
                'direct': sum(row['direct_allocated'] for row in all_rows),
            },
            'score_distributions_all_available_cases': {k: describe(all_rows, k) for k in SCORE_RANGES},
            'methods': {k: {**dict(totals[k]), 'equal_context_mean_credit': number(means[k]),
                           'paired_context_bootstrap_95_percent': pair_interval(context_means, k)} for k in KEYS},
            'candidate_minus': candidate_vs, 'contexts': details}, passes


def report(freeze, refs, selection):
    target_policy = refs['policy']
    require(target_policy in POLICIES, 'Unrecognized reference policy')
    groups = {p: defaultdict(list) for p in POPS}
    reference_states = {'accepted', 'individual_ratings_unavailable', 'invalid_individual_ratings',
                        'missing_or_invalid_released_scalar'}
    for (panel, context, case), pred, ref in zip(selection, freeze['cases'], refs['cases'], strict=True):
        require(all(pred[k] == ref[k] for k in IDENTITY) and case['model_sha256'] == ref['model_sha256'],
                'Prediction/reference case join differs')
        target = numeric(ref['target'])
        state = ref['state']
        require(state in reference_states and ((target is not None) == (state == 'accepted')),
                'Reference acceptance state differs')
        require(target is None or 1 <= target <= 5, 'Reference outside protocol scale')
        row = {'context_ordinal': pred['context_ordinal'], 'model_sha256': ref['model_sha256'], 'reference_state': state,
               'prediction_state': pred['state'], 'canonical': numeric(pred['canonical']),
               'confidence_projection': numeric(pred['confidence_projection']), 'direct': numeric(pred['direct']),
               'human_coherence': target, 'shorter_word_count': -pred['words'], 'all_tie': 0,
               'cwr_allocated': pred['cwr_allocated'], 'direct_allocated': pred['direct_allocated']}
        groups[pred['population']][pred['context_ordinal']].append(row)
    panels = {}
    # Exact source label only. Do not infer a generator identity from order or ratings.
    gpt3_exact = {sha(label.encode('utf8')) for label in ('gpt3', 'gpt-3', 'GPT-3')}
    for pop, contexts in groups.items():
        matched = list(contexts.values())
        require(len(matched) == 12, 'Wrong number of frozen contexts')
        panel, passes = summarize(matched, 4)
        panel['population_role'] = 'primary' if pop == 'crowdsource' else 'secondary_descriptive'
        if pop == 'crowdsource':
            panel['passes_pre_set_practical_screen'] = passes
        if all(sum(row['model_sha256'] in gpt3_exact for row in group) == 1 for group in matched):
            without_gpt3 = [[row for row in group if row['model_sha256'] not in gpt3_exact] for group in matched]
            panel['excluding_gpt3_diagnostic'], _ = summarize(without_gpt3, 3)
        else:
            panel['excluding_gpt3_diagnostic'] = {'available': False, 'reason': 'No unique exact source GPT-3 label established across contexts'}
        panels[pop] = panel
    return {'policy': 'nextchapter_coherence_aggregate_v1', 'target_policy': target_policy,
            'target_label': ('Released scalar coherence result; aggregation unspecified.'
                             if target_policy == SCALAR else 'Exact arithmetic mean of three released 1–5 ratings.'),
            'original_three_individual_ratings_comparison_available': any(
                row['state'] == 'accepted' for row in refs['cases']) if target_policy == ORIGINAL else False,
            'prediction_freeze_sha256': refs['prediction_freeze_sha256'],
            'join_sha256': freeze['join_sha256'], 'terminal_sha256': freeze['terminal_sha256'],
            'selection_sha256': refs['selection_sha256'], 'protocol_sha256': refs['protocol_sha256'],
            'amendment_sha256': refs['amendment_sha256'],
            'model_attempts_planned': 192, 'model_attempts_allocated': freeze['allocations_verified'],
            'native_receipts_replayed': freeze['native_receipts_replayed'], 'cases_completed': freeze['completed'],
            'bootstrap': {'unit': 'evaluable_context', 'draws': DRAWS, 'seed': SEED, 'interpretation': 'descriptive'},
            'populations': panels}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prediction-freeze-sha256', required=True)
    parser.add_argument('--references-sha256', required=True)
    parser.add_argument('--policy', choices=POLICIES, required=True)
    args = parser.parse_args()
    output = ROOT / f'aggregate-{args.policy}.json'
    require(not output.exists(), 'Aggregate already exists')
    freeze = checked_freeze(args.prediction_freeze_sha256)
    refs_path = ROOT / f'references-{args.policy}.private.json'
    data = refs_path.read_bytes()
    require(sha(data) == args.references_sha256, 'Reference projection digest differs')
    refs = json.loads(data)
    amendment_pin = PINS[ROOT / 'AMENDMENT-RELEASED-SCALAR-v1.md'] if args.policy == SCALAR else None
    require(refs['policy'] == args.policy and refs['prediction_freeze_sha256'] == args.prediction_freeze_sha256
            and refs['selection_sha256'] == freeze['selection_sha256'] and refs['protocol_sha256'] == freeze['protocol_sha256']
            and refs['amendment_sha256'] == amendment_pin
            and refs['projector_sha256'] == sha((ROOT / 'project_references_v1.py').read_bytes()),
            'Reference provenance differs')
    manifest = json.loads(pinned(ROOT / 'inputs-private-v1' / 'manifest.json'))
    require(refs['sources'] == {p['population']: p['source'] for p in manifest['panels']},
            'Reference sources differ from selected source')
    result = report(freeze, refs, selected_rows(manifest, freeze))
    result['reference_projection_sha256'] = args.references_sha256
    result['analysis_sha256'] = sha(Path(__file__).read_bytes())
    print(json.dumps({'sha256': write_new(output, result), 'policy': args.policy}))


if __name__ == '__main__':
    main()
