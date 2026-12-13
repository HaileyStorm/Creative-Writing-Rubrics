"""Compare frozen passage predictions to the released reader ratings."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import math
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_SHA = 'b17f83dd07686986f053a5b1e52c7b0d70fb60d442a881e7a2541938ed214f8d'
SOURCE_SHA = 'f9df75051663ed73c03ec8b6fdb99a6954da0d97cd7214df2494f45b4715e358'
ADDENDUM_SHA = 'a491fdc2c8e5da63c0e6c3eeb090ef8d49f99e32e7a25245a848c887f279119e'
MAP = {
    'grammar': ('grammar_cohesion', 'core.mechanics_and_presentation.grammar'),
    'coherence': ('coherence', 'craft.narrative.plot_and_causality.causal_chain'),
    'language_use': ('language_use', 'core.voice_and_stylistic_identity.distinctive'),
    'engagement': ('engagement', 'craft.narrative.narrative_momentum.voice_pull'),
}
DIMENSIONS = ('grammar', 'coherence', 'vocabulary', 'language_use', 'engagement', 'overall')
DIRECT = ('grammar_cohesion', 'coherence', 'vocabulary', 'language_use', 'engagement', 'overall')
SCALE = (1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5)
SOURCE_MODELS = ('gemini-2.0-flash', 'gemini-3.8-flash', 'gpt-4o', 'gpt-5.6-terra')
SOURCE_DIMENSIONS = ('grammar', 'coherence', 'language_use')

def digest(raw):
    return sha256(raw).hexdigest()

def value(raw):
    if raw is None:
        return None
    if type(raw) not in (int, float) or not math.isfinite(raw) or raw not in SCALE:
        raise ValueError('Unexpected human rating representation')
    return raw

def validate(plan, freeze):
    if (freeze.get('policy') != 'sigma_passage_prediction_freeze_v1' or freeze.get('plan_sha256') != PLAN_SHA
            or freeze.get('source_sha256') != SOURCE_SHA or freeze.get('planned_cases') != 25
            or freeze.get('reference_ratings_interpreted') is not False):
        raise ValueError('Incompatible prediction freeze')
    rows = freeze['cases']
    if len(rows) != 25 or [r['ordinal'] for r in rows] != list(range(1, 26)):
        raise ValueError('Unexpected prediction inventory')
    for row, spec in zip(rows, plan['cases']):
        if any(row[k] != spec[k] for k in ('ordinal', 'response_id', 'prompt_id', 'writer', 'kind', 'artifact')):
            raise ValueError('Prediction/source identity differs')
        if row['disposition'] == 'completed':
            if (set(row['cwr']) != set(plan['cwr_question_ids']) or set(row['direct']) != set(DIRECT)
                    or any(x not in ('YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS') for x in row['cwr'].values())
                    or any(type(x) not in (int, float) or x not in SCALE for x in row['direct'].values())):
                raise ValueError('Unsupported prediction')
        elif row['disposition'] not in ('attempt_failed', 'not_recorded_by_serial_wrapper'):
            raise ValueError('Unsupported disposition')
    if sum(r['disposition'] == 'completed' for r in rows) != freeze['completed_cases']:
        raise ValueError('Completion count differs')
    if not any(a['prompt_id'] == b['prompt_id'] and a['disposition'] == b['disposition'] == 'completed'
               and any(a['cwr'][qid] in ('YES', 'NO') and b['cwr'][qid] in ('YES', 'NO')
                       for _, qid in MAP.values()) for a, b in combinations(rows, 2)):
        raise ValueError('No comparable completed CWR pair; reader ratings remain unopened')
    return rows

def direction(a, b):
    return (a > b) - (a < b)

def source_value(raw):
    if type(raw) not in (int, float) or not math.isfinite(raw) or not 1 <= raw <= 5:
        return None
    return raw

def source_model_projection(reviews):
    """Keep only named model scores; malformed, absent or duplicate entries are unavailable."""
    entries = {name: [] for name in SOURCE_MODELS}
    if isinstance(reviews, list):
        for item in reviews:
            if isinstance(item, dict) and isinstance(item.get('reviewer'), str) and item['reviewer'] in entries:
                entries[item['reviewer']].append(item)
    result = {}
    for name, found in entries.items():
        result[name] = {direct: source_value(found[0].get(direct)) if len(found) == 1 else None
                        for direct in (MAP[h][0] for h in SOURCE_DIMENSIONS)}
    return result

def analyze_saved_models(rows, refs, saved):
    """Compare each source model with CWR/direct on a separate matched set."""
    groups = sorted({r['prompt_id'] for r in rows})
    output = {}
    for human in SOURCE_DIMENSIONS:
        direct, qid = MAP[human]
        output[human] = {}
        for model in SOURCE_MODELS:
            group_results = {}
            for group in groups:
                members = [r for r in rows if r['prompt_id'] == group]
                reviewers = set().union(*(set(refs[r['response_id']]) for r in members))
                exclusion = Counter()
                counts = {name: Counter() for name in ('cwr', 'direct', 'source_model')}
                for a, b in combinations(members, 2):
                    for reviewer in reviewers:
                        if a['disposition'] != 'completed' or b['disposition'] != 'completed':
                            exclusion['model_case_unavailable'] += 1
                            continue
                        ha = refs[a['response_id']].get(reviewer, {}).get(human)
                        hb = refs[b['response_id']].get(reviewer, {}).get(human)
                        sa = saved[a['response_id']][model][direct]
                        sb = saved[b['response_id']][model][direct]
                        if ha is None or hb is None:
                            exclusion['human_missing'] += 1
                        elif a['cwr'][qid] not in ('YES', 'NO') or b['cwr'][qid] not in ('YES', 'NO'):
                            exclusion['cwr_unavailable'] += 1
                        elif sa is None or sb is None:
                            exclusion['source_model_unavailable'] += 1
                        else:
                            reference = direction(ha, hb)
                            for name, pa, pb in (
                                ('cwr', int(a['cwr'][qid] == 'YES'), int(b['cwr'][qid] == 'YES')),
                                ('direct', a['direct'][direct], b['direct'][direct]),
                                ('source_model', sa, sb)):
                                predicted = direction(pa, pb)
                                label = ('either_tie' if reference == 0 or predicted == 0 else
                                         'agreement' if predicted == reference else 'opposition')
                                counts[name][label] += 1
                totals = {name: sum(c.values()) for name, c in counts.items()}
                if len(set(totals.values())) != 1 or totals['cwr'] + sum(exclusion.values()) != 10 * len(reviewers):
                    raise ValueError('Saved-model matched denominators differ')
                n = totals['cwr']
                methods = {name: {'agreement': c['agreement'], 'opposition': c['opposition'],
                                  'either_tie': c['either_tie'],
                                  'mean_credit': (c['agreement'] + .5*c['either_tie']) / n if n else None}
                           for name, c in counts.items()}
                group_results[group] = {'planned_passage_pairs': 10, 'reviewers_observed_on_completed_cases': len(reviewers),
                                        'pair_reviewer_slots': 10 * len(reviewers), 'matched_slots': n,
                                        'exclusions': dict(exclusion), 'methods': methods}
            represented = [g for g in group_results.values() if g['matched_slots']]
            means = {name: (sum(g['methods'][name]['mean_credit'] for g in represented) / len(represented)
                            if represented else None) for name in ('cwr', 'direct', 'source_model')}
            output[human][model] = {'groups': group_results, 'groups_with_matched_slots': len(represented),
                                     'equal_prompt_mean_credit_available': means}
    return output

def analyze(rows, refs):
    groups = sorted({r['prompt_id'] for r in rows})
    if len(groups) != 5 or any(sum(r['prompt_id'] == g for r in rows) != 5 for g in groups):
        raise ValueError('Prompt membership differs')
    human_distributions = {d: Counter() for d in DIMENSIONS}
    direct_distributions = {d: Counter() for d in DIRECT}
    cwr_distributions = {qid: Counter() for _, qid in MAP.values()}
    for row in rows:
        for ratings in refs[row['response_id']].values():
            for dimension in DIMENSIONS:
                score = ratings[dimension]
                human_distributions[dimension]['missing' if score is None else str(score)] += 1
        if row['disposition'] == 'completed':
            for dimension in DIRECT:
                direct_distributions[dimension][str(row['direct'][dimension])] += 1
            for qid in cwr_distributions:
                cwr_distributions[qid][row['cwr'][qid]] += 1
    dimensions = {}
    for human, (direct, qid) in MAP.items():
        output_groups = {}
        for group in groups:
            members = [r for r in rows if r['prompt_id'] == group]
            reviewer_ids = set().union(*(set(refs[r['response_id']]) for r in members))
            exclusions, counts = Counter(), {'cwr': Counter(), 'direct': Counter()}
            model_ties = Counter()
            planned = 0
            for a, b in combinations(members, 2):
                for reviewer in reviewer_ids:
                    planned += 1
                    ra = refs[a['response_id']].get(reviewer, {}).get(human)
                    rb = refs[b['response_id']].get(reviewer, {}).get(human)
                    if a['disposition'] != 'completed' or b['disposition'] != 'completed':
                        exclusions['model_case_unavailable'] += 1
                    elif ra is None or rb is None:
                        exclusions['human_missing'] += 1
                    elif a['cwr'][qid] not in ('YES', 'NO') or b['cwr'][qid] not in ('YES', 'NO'):
                        exclusions['cwr_unavailable'] += 1
                    else:
                        reference = direction(ra, rb)
                        for name, pa, pb in (
                            ('cwr', int(a['cwr'][qid] == 'YES'), int(b['cwr'][qid] == 'YES')),
                            ('direct', a['direct'][direct], b['direct'][direct])):
                            predicted = direction(pa, pb)
                            if predicted == 0:
                                model_ties[name] += 1
                            label = ('either_tie' if reference == 0 or predicted == 0 else
                                     'agreement' if predicted == reference else 'opposition')
                            counts[name][label] += 1
                        if reference == 0:
                            exclusions['human_tie_included'] += 1
            eligible = sum(counts['cwr'].values())
            if eligible != sum(counts['direct'].values()) or planned != eligible + sum(exclusions[k] for k in ('human_missing', 'model_case_unavailable', 'cwr_unavailable')):
                raise ValueError('Pair-reviewer denominator differs')
            methods = {}
            for name in ('cwr', 'direct'):
                c = counts[name]
                methods[name] = {'agreement': c['agreement'], 'opposition': c['opposition'], 'either_tie': c['either_tie'],
                                 'model_ties': model_ties[name],
                                 'mean_credit': (c['agreement'] + .5*c['either_tie']) / eligible if eligible else None}
            unavailable_pairs = sum(a['disposition'] != 'completed' or b['disposition'] != 'completed'
                                    for a, b in combinations(members, 2))
            output_groups[group] = {'planned_passage_pairs': 10, 'pairs_with_unavailable_case': unavailable_pairs,
                                    'reviewers_observed_on_completed_cases': len(reviewer_ids),
                                    'reviewer_slot_scope': 'union of reviewers observed on completed cases within prompt',
                                    'pair_reviewer_slots': planned,
                                    'matched_slots': eligible, 'exclusions_and_human_ties': dict(exclusions), 'methods': methods}
        represented = [g for g in output_groups.values() if g['matched_slots']]
        equal_prompt = {name: (sum(g['methods'][name]['mean_credit'] for g in represented) / len(represented)
                               if represented else None) for name in ('cwr', 'direct')}
        dimensions[human] = {'groups': output_groups, 'groups_with_matched_slots': len(represented),
                             'equal_prompt_mean_credit_available': equal_prompt}
    return {'human_rating_distributions': {k: dict(v) for k, v in human_distributions.items()},
            'direct_rating_distributions': {k: dict(v) for k, v in direct_distributions.items()},
            'cwr_state_distributions': {k: dict(v) for k, v in cwr_distributions.items()},
            'matched_dimensions': dimensions}


def public_summary(result):
    dimensions = {}
    for dim, item in result['results']['matched_dimensions'].items():
        groups = list(item['groups'].values())
        methods = {}
        for arm in ('cwr', 'direct'):
            totals = {k: sum(g['methods'][arm].get(k, 0) for g in groups)
                      for k in ('agreement', 'opposition', 'either_tie', 'model_ties')}
            totals['equal_prompt_mean_credit'] = item['equal_prompt_mean_credit_available'][arm]
            methods[arm] = totals
        reasons = Counter()
        for group in groups:
            reasons.update(group['exclusions_and_human_ties'])
        dimensions[dim] = {'groups_with_matched_slots': item['groups_with_matched_slots'],
                           'planned_passage_pairs': sum(g['planned_passage_pairs'] for g in groups),
                           'pair_reviewer_slots': sum(g['pair_reviewer_slots'] for g in groups),
                           'matched_slots': sum(g['matched_slots'] for g in groups),
                           'exclusions_and_human_ties': dict(sorted(reasons.items())), 'methods': methods}
    saved = {}
    for dim, models in result['saved_source_models_secondary'].items():
        saved[dim] = {}
        for label, item in models.items():
            groups = list(item['groups'].values())
            saved[dim][label] = {'groups_with_matched_slots': item['groups_with_matched_slots'],
                                 'matched_slots': sum(g['matched_slots'] for g in groups),
                                 'equal_prompt_mean_credit': item['equal_prompt_mean_credit_available']}
    return {'policy':'sigma_passage_public_summary_v1', 'planned_cases': result['planned_cases'],
            'completed_cases': result['completed_cases'], 'prediction_freeze_sha256': result['freeze_sha256'],
            'source_sha256': result['source_sha256'], 'plan_sha256': result['plan_sha256'],
            'original_analysis_sha256': 'a9e896ceddddab3ba9f372e75febfdce7b6adff1839a2ad39be1f3fdf208527f',
            'cwr_state_distributions': result['results']['cwr_state_distributions'],
            'direct_rating_distributions': result['results']['direct_rating_distributions'],
            'human_rating_distributions': result['results']['human_rating_distributions'],
            'matched_dimensions': dimensions, 'saved_source_models_secondary': saved,
            'limitations': result['limitations']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('study_directory', type=Path)
    parser.add_argument('--freeze-sha256', required=True)
    args = parser.parse_args()
    global HERE
    HERE = args.study_directory.resolve()
    plan_raw = (HERE / 'frozen-development-v1/plan.json').read_bytes()
    freeze_raw = (HERE / 'predictions-freeze-v1.json').read_bytes()
    addendum = (HERE / 'SAVED_COMPARATOR_ADDENDUM_V1.md').read_bytes()
    if digest(plan_raw) != PLAN_SHA or digest(freeze_raw) != args.freeze_sha256 or digest(addendum) != ADDENDUM_SHA:
        raise ValueError('Plan, addendum or prediction freeze differs')
    plan, freeze = json.loads(plan_raw), json.loads(freeze_raw)
    rows = validate(plan, freeze)  # Prediction binding is checked before rating access.
    source = (HERE / 'source-test.jsonl').read_bytes()
    if digest(source) != SOURCE_SHA:
        raise ValueError('Reference source differs')
    wanted = {r['response_id']: r for r in rows}
    refs, saved = {}, {}
    for line in source.splitlines():
        row = json.loads(line)
        identity = row['response_id']
        if identity not in wanted:
            continue
        spec = wanted[identity]
        data = row['response_text'].encode('utf-8')
        if (identity in refs or row['prompt_id'] != spec['prompt_id'] or row['writer'] != spec['writer']
                or {'bytes': len(data), 'sha256': digest(data)} != spec['artifact']):
            raise ValueError('Source passage binding differs')
        reviewers = {}
        if spec['disposition'] != 'completed':
            refs[identity] = reviewers
            continue
        if not isinstance(row['human_reviews'], list):
            raise ValueError('Human review list is unavailable')
        for review in row['human_reviews']:
            reviewer = review.get('reviewer')
            if not isinstance(reviewer, str) or not reviewer or reviewer in reviewers:
                raise ValueError('Missing or duplicate reviewer')
            reviewers[reviewer] = {d: value(review.get(d)) for d in DIMENSIONS}
        refs[identity] = reviewers
        saved[identity] = source_model_projection(row.get('ai_reviews'))
    if set(refs) != set(wanted):
        raise ValueError('Selected references missing')
    result = {'policy': 'sigma_passage_alignment_development_v1', 'plan_sha256': PLAN_SHA,
              'freeze_sha256': args.freeze_sha256, 'source_sha256': SOURCE_SHA, 'saved_comparator_addendum_sha256': ADDENDUM_SHA,
              'planned_cases': 25, 'completed_cases': freeze['completed_cases'],
              'results': analyze(rows, refs),
              'saved_source_models_secondary': analyze_saved_models(rows, refs, saved),
              'limitations': 'Exposed, selected development sample with repeated writers/prompts/reviewers; matched denominators are conditional. Source premises and human/model provenance remain unverified. CWR leaves and source dimensions are not equivalent. Overall incorporates other dimensions. This is not population validation, independent confirmation, statistical confidence or candidate promotion.'}
    payload = (json.dumps(public_summary(result), sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    import sys
    sys.stdout.buffer.write(payload)


if __name__ == '__main__':
    main()
