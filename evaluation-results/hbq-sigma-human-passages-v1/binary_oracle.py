"""Retrospective, in-sample binary-order ceiling for the saved Sigma panel.

Reads the original selected human ratings in memory; emits aggregates only.
This descriptive oracle fits its binary assignments to these same ratings.
"""
import argparse
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import math
import sys

import recount as prior

FREEZE = '0068e0159fad863c0ff0defb1c27b861f86f2a6a5b9edb681dbd9e08f53ac8d1'
ANALYSIS = 'a9e896ceddddab3ba9f372e75febfdce7b6adff1839a2ad39be1f3fdf208527f'


def load_pinned(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'Unexpected bytes: {path.name}')
    return json.loads(raw)


def credit(reference, prediction):
    if reference == 0 or prediction == 0:
        return .5
    return float(reference == prediction)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('study_directory', type=Path)
    args = parser.parse_args()
    HERE = args.study_directory.resolve()
    plan = load_pinned(HERE / 'frozen-development-v1/plan.json', prior.PLAN_SHA)
    freeze = load_pinned(HERE / 'predictions-freeze-v1.json', FREEZE)
    earlier = load_pinned(HERE / 'alignment-aggregate-v1.json', ANALYSIS)
    rows = prior.validate(plan, freeze)
    if any(r['disposition'] != 'completed' for r in rows):
        raise ValueError('This projection requires the complete saved panel')
    wanted = {r['response_id']: r for r in rows}
    source = HERE / 'source-test.jsonl'
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != prior.SOURCE_SHA:
        raise ValueError('Reference source differs')
    refs = {}
    for line in raw.splitlines():
        item = json.loads(line)
        identity = item['response_id']
        if identity not in wanted:
            continue
        expected = wanted[identity]
        text = item['response_text'].encode('utf8')
        if (identity in refs or item['prompt_id'] != expected['prompt_id']
                or item['writer'] != expected['writer']
                or {'bytes': len(text), 'sha256': sha256(text).hexdigest()} != expected['artifact']):
            raise ValueError('Reference and frozen passage differ')
        ratings = {}
        for review in item['human_reviews']:
            reviewer = review.get('reviewer')
            if not isinstance(reviewer, str) or not reviewer or reviewer in ratings:
                raise ValueError('Missing or duplicate reviewer')
            ratings[reviewer] = {d: prior.value(review.get(d)) for d in prior.MAP}
        refs[identity] = ratings
    if set(refs) != set(wanted):
        raise ValueError('Selected reference missing')
    result = {}
    for dimension, (direct_key, question) in prior.MAP.items():
        group_stats = []
        for group in sorted({r['prompt_id'] for r in rows}):
            members = [r for r in rows if r['prompt_id'] == group]
            if len(members) != 5:
                raise ValueError('Expected five passages in each prompt group')
            reviewers = set().union(*(refs[r['response_id']] for r in members))
            slots = []
            for i, j in combinations(range(len(members)), 2):
                a, b = members[i], members[j]
                for reviewer in reviewers:
                    x = refs[a['response_id']].get(reviewer, {}).get(dimension)
                    y = refs[b['response_id']].get(reviewer, {}).get(dimension)
                    if x is None or y is None or a['cwr'][question] not in ('YES', 'NO') or b['cwr'][question] not in ('YES', 'NO'):
                        continue
                    slots.append((i, j, prior.direction(x, y)))
            if not slots:
                raise ValueError('No matched slots')
            def score(values):
                return sum(credit(ref, prior.direction(values[i], values[j])) for i, j, ref in slots) / len(slots)
            actual = score([int(r['cwr'][question] == 'YES') for r in members])
            direct = score([r['direct'][direct_key] for r in members])
            oracle = max(score(bits) for bits in product((0, 1), repeat=len(members)))
            old = earlier['results']['matched_dimensions'][dimension]['groups'][group]
            if (len(slots) != old['matched_slots']
                    or not math.isclose(actual, old['methods']['cwr']['mean_credit'], abs_tol=1e-12)
                    or not math.isclose(direct, old['methods']['direct']['mean_credit'], abs_tol=1e-12)):
                raise ValueError('Original matched results do not reproduce')
            group_stats.append((len(slots), actual, direct, oracle))
        result[dimension] = {
            'groups': len(group_stats),
            'matched_slots': sum(x[0] for x in group_stats),
            'equal_prompt_cwr_credit': sum(x[1] for x in group_stats)/len(group_stats),
            'equal_prompt_direct_credit': sum(x[2] for x in group_stats)/len(group_stats),
            'equal_prompt_binary_in_sample_oracle_credit': sum(x[3] for x in group_stats)/len(group_stats),
        }
    output = {'policy': 'sigma_binary_order_in_sample_oracle_v1',
              'freeze_sha256': FREEZE, 'source_sha256': prior.SOURCE_SHA,
              'prior_aggregate_sha256': ANALYSIS, 'dimensions': result,
              'method': 'For each prompt and dimension enumerate all 32 assignments of five passages to a binary score, choosing the assignment maximizing the original half-tie credit on the exact matched reviewer/pair slots. Average group maxima equally.',
              'limitations': 'Retrospective maximum fitted to these same exposed human ratings; not a generalization estimate, human reliability ceiling, realizable classifier, model result, or proof that the selected CWR leaf and rating measure the same construct. Passage pairs and reviewers are dependent. No individual ratings, assignments, group IDs or passage text are output.'}
    payload = (json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    sys.stdout.buffer.write(payload)


if __name__ == '__main__':
    main()
