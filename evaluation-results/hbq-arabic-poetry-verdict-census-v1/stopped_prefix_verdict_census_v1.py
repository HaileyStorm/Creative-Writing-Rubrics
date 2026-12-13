"""Count saved four-state verdicts from completed Arabic poetry cases."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

PLAN = '093a9d99febbdf334b7c6c9e06866458dd2d195eb7006a3483cd54cb17a3f9c1'
HELD = '6e7231b371d64b627fc05bbd0339f24a7567f122c24d4b6d7ffee92501446bf3'
ANALYSIS = '54ad8f69899620ea51621a70a2bffb873177a6c1779ad718690912b128c20d8c'
STATES = ('YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError('Saved input changed: ' + path.name)
    return raw


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError('Duplicate JSON key')
        result[k] = v
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    plan = json.loads(read(root/'pilot-v2'/'plan.json', PLAN))
    held = json.loads(read(root/'live-pilot-v3'/'held.json', HELD))
    old = json.loads(read(root/'pilot-analysis-v6.json', ANALYSIS))
    if held['completed'] != 10 or old['completed_cases'] != 10 or old['end_record_sha256'] != HELD:
        raise ValueError('Stopped prefix differs')
    compiled = json.loads(read(root/'pilot-v2'/'cwr-compiled.json', plan['compiled_sha256']))
    entries = []
    for field, role in (('domain_questions', 'domain'), ('hard_gates', 'hard_gate'),
                        ('supplemental_questions', 'supplemental')):
        entries.extend((item['question']['id'], role, item.get('domain_id')) for item in compiled[field])
    for group in compiled['penalty_groups']:
        entries.extend((item['question']['id'], 'penalty', group['module_id']) for item in group['questions'])
    if len(entries) != 95 or len({x[0] for x in entries}) != 95:
        raise ValueError('Compiled membership differs')
    membership = {qid: (role, domain) for qid, role, domain in entries}
    by_question, by_role = defaultdict(Counter), defaultdict(Counter)
    case_ranges = {state: [] for state in STATES}
    completed = 0
    for row in plan['cases']:
        directory = root/'live-pilot-v3'/row['case']
        if not (directory/'completed.json').is_file():
            continue
        done = json.loads((directory/'completed.json').read_bytes())
        if done['case'] != row['case'] or done['cwr_verdicts'] != 95 or done['cwr_status'] != 'SCORED':
            raise ValueError('Completed case differs')
        score = json.loads(read(directory/'cwr'/'score.json', done['cwr_score_sha256']))
        if score['status'] != 'SCORED' or score['hard_gate_status'] != 'VALID':
            raise ValueError('Score status differs')
        raw = read(directory/'cwr'/'verdicts.jsonl', done['cwr_verdicts_sha256'])
        records = [json.loads(line, object_pairs_hook=unique) for line in raw.decode('utf-8').split('\n') if line.strip(' \t\r')]
        ids = [x.get('question_id') for x in records]
        if len(ids) != 95 or len(set(ids)) != 95 or set(ids) != set(membership):
            raise ValueError('Saved bank membership differs')
        counts = Counter()
        for record in records:
            state = record['verdict']
            if state not in STATES or record['bundle_id'] != compiled['bundle_id']:
                raise ValueError('Unexpected saved verdict')
            qid = record['question_id']
            by_question[qid][state] += 1
            by_role[membership[qid][0]][state] += 1
            counts[state] += 1
        for state in STATES:
            case_ranges[state].append(counts[state])
        completed += 1
    if completed != 10:
        raise ValueError('Completed-case count differs')
    questions = [{'question_id': qid, 'role': role, 'domain_or_module': domain,
                  'states': {state: by_question[qid][state] for state in STATES}}
                 for qid, role, domain in entries]
    counts = {role: {state: values[state] for state in STATES} for role, values in sorted(by_role.items())}
    result = {'policy': 'arabic_poetry_stopped_prefix_verdict_census_v1',
              'inputs': {'plan_sha256': PLAN, 'held_sha256': HELD, 'analysis_sha256': ANALYSIS,
                         'compiled_sha256': plan['compiled_sha256']},
              'scope': {'planned_cases': 25, 'completed_cases': completed, 'missing_cases': 15,
                        'criteria_per_case': 95, 'saved_verdicts': 950},
              'role_state_counts': counts, 'questions': questions,
              'case_state_count_ranges': {state: {'minimum': min(values), 'maximum': max(values)}
                                          for state, values in case_ranges.items()},
              'limitations': ['Saved four-state verdicts, not independent votes, human labels or native receipt replay.',
                              'The sequential stopped development prefix omits 15 planned cases and may be selected or dependent.',
                              'NOT_APPLICABLE and CANNOT_ASSESS can be legitimate; counts do not identify errors or causal effects.',
                              'JSONL records, evidence and notes are decoded locally; no individual poem, rationale or case verdict is emitted.']}
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(raw)
    top = sorted(((x['states']['CANNOT_ASSESS'], x['states']['NOT_APPLICABLE'], x['question_id']) for x in questions), reverse=True)[:8]
    print(json.dumps({'sha256': sha(raw), 'scope': result['scope'], 'role_state_counts': counts,
                      'most_unassessed': top}, sort_keys=True))


if __name__ == '__main__':
    main()
