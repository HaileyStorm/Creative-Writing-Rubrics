"""Describe saved six-root revision dispositions by form; no source prose emitted."""
from collections import Counter, defaultdict
from hashlib import sha256
import argparse
import json
from pathlib import Path

PINS = {
    'revision-plan-v3.json': '8b1e9727f6733ed87cc2afb4980a68fb8207de44f9c71f0b6117a3743525df76',
    'comparison-analysis-v2.json': 'b4df4846433047846f409664315c974232102e9d69ebcea5492b94111329f268',
    'targeted-summary-v1.json': '4a3635a35d06209bbbb81842cdeddf041f27726fdc4693dfed145b2eeb0fc7e4',
}
FORMS = {'short_narrative': 'short_story', 'poem': 'poem', 'novel_work_segment': 'novel_excerpt'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_root', type=Path)
    args = parser.parse_args()
    loaded = {}
    for name, expected in PINS.items():
        raw = (args.data_root / name).read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise ValueError('Unexpected input: ' + name)
        loaded[name] = json.loads(raw)
    plan = loaded['revision-plan-v3.json']
    comparison = loaded['comparison-analysis-v2.json']
    target = loaded['targeted-summary-v1.json']
    if (plan['planned_roots'] != 6 or len(plan['requests']) != 12
            or comparison['completed_requests'] != 12 or target['physical_requests_completed'] != 12):
        raise ValueError('Incomplete source study')
    cases = defaultdict(list)
    for row in plan['requests']:
        cases[str(row['case'])].append(row)
    if set(cases) != set(map(str, range(1, 7))):
        raise ValueError('Unexpected case inventory')
    counts = {name: {'roots': 0, 'overall': Counter(), 'voice': Counter(), 'targeted': Counter()}
              for name in FORMS.values()}
    for case, rows in cases.items():
        if (len(rows) != 2 or {r['condition'] for r in rows} != {'generic','cwr_derived'}
                or len({r['form'] for r in rows}) != 1 or len({r['family_id'] for r in rows}) != 1
                or len({r['source_sha256'] for r in rows}) != 1):
            raise ValueError('Unmatched revision pair')
        form = FORMS[rows[0]['form']]
        comp = comparison['dispositions_private'][case]
        criterion = target['roots'][case]
        if (comp['overall'] not in ('ORIGINAL_A','ORIGINAL_B','TIE','ORDER_DISCORDANT','CANNOT_ASSESS')
                or comp['voice'] not in ('ORIGINAL_A','ORIGINAL_B','TIE','ORDER_DISCORDANT','CANNOT_ASSESS')):
            raise ValueError('Unexpected pairwise disposition')
        group = counts[form]
        group['roots'] += 1
        group['overall'][comp['overall']] += 1
        group['voice'][comp['voice']] += 1
        group['targeted'][criterion['generic'] + '/' + criterion['cwr_derived']] += 1
    if any(v['roots'] != 2 for v in counts.values()):
        raise ValueError('Unexpected form membership')
    overall = Counter()
    for value in counts.values(): overall.update(value['overall'])
    if dict(overall) != comparison['counts']['overall']:
        raise ValueError('Form counts do not reconcile with original aggregate')
    result = {'policy': 'revision_feedback_form_sensitivity_v1', 'inputs_sha256': PINS,
              'groups': {name: {'roots': v['roots'], 'overall': dict(v['overall']),
                                'voice': dict(v['voice']), 'targeted_generic_cwr': dict(v['targeted'])}
                         for name,v in counts.items()},
              'limitations': 'Post-hoc descriptions of two selected AI-generated roots per form, judged by the same model; no population, causal or human-validation inference. JSON parsers read the full retained records, including private prompt and result fields, but output aggregate states only.'}
    print(json.dumps(result, sort_keys=True, indent=2))

if __name__ == '__main__':
    main()
