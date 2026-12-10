"""Reproduce a public-source nonlinear-story comparator summary, offline."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

PINS = {
    'cued': 'd019c962270e18e4b0ec3b45792b0b61eb9c66cebcd8c5f3640345440fc0eeb6',
    'free': 'dcf1334479604b3a9a5b8212d834bcc34efbba3eeb58d788d05f4dd9edb5c556',
    'pairwise': '55fe9a60deeda6276ff0340039b2dc4b18d61b588318cd04410d4bff97ae4403',
    'pds': 'b72d4e78f1ccb339d10b17d4ad681f694bbdd2bcd84235da339e97ed75d41f79',
}
IDS = {'S01', 'S02', 'S03', 'S05', 'S06', 'S07', 'S09', 'S10', 'S12', 'S13', 'S27', 'S45', 'S51', 'S75'}
FIELDS = ('authenticity', 'empathy', 'engagement', 'emotion_provocation', 'narrative_complexity')
REFUSAL = "I'm sorry, but I cannot assist with that request."

def read(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Source bytes differ: ' + path.name)
    return [json.loads(line) for line in raw.splitlines()]

def index(rows, key):
    result = {}
    for row in rows:
        identity = key(row)
        if identity in result:
            raise ValueError('Duplicate source identity')
        result[identity] = row
    return result

def direction(a, b):
    return 'CUED' if a > b else 'FREE' if b > a else 'TIE'

def disposition(choices):
    if not isinstance(choices, list) or len(choices) != 2 or any(x not in ('A', 'B', 'tie') for x in choices):
        raise ValueError('Unsupported saved pairwise output')
    return ('CUED' if choices == ['A', 'B'] else 'FREE' if choices == ['B', 'A'] else
            'TIE' if choices == ['tie', 'tie'] else 'ORDER_DISCORDANT')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in PINS:
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    data = {name: read(getattr(args, name), sha) for name, sha in PINS.items()}
    inputs = {}
    for arm, task in (('cued', 'T5_prose_cued'), ('free', 'T5b_prose_free')):
        records = data[arm]
        if any(r.get('model') != 'GPT-5.6 Sol' or r.get('task') != task or r.get('status') != 'ok' for r in records):
            raise ValueError('Unexpected source generation metadata')
        inputs[arm] = index(records, lambda r: r['story_id'])
        if set(inputs[arm]) != IDS:
            raise ValueError('Generation inventory differs')
    selected = lambda r: r.get('generator') == 'GPT-5.6 Sol' and r.get('judge') == 'Gemini 3.1 Pro'
    pairwise = index((r for r in data['pairwise'] if selected(r)), lambda r: r['story_id'])
    depth = index((r for r in data['pds'] if selected(r)), lambda r: (r['story_id'], r['task']))
    tasks = ('T5_prose_cued', 'T5b_prose_free')
    if set(pairwise) != IDS or set(depth) != {(sid, task) for sid in IDS for task in tasks}:
        raise ValueError('Judgment inventory differs')
    totals = {name: Counter() for name in ('pairwise', 'pds', 'length', 'pairwise_vs_pds')}
    unavailable = []
    for sid in sorted(IDS):
        a, b = (inputs[arm][sid]['text'] for arm in ('cued', 'free'))
        if not isinstance(a, str) or not isinstance(b, str) or not a.strip() or not b.strip():
            raise ValueError('Invalid source prose')
        if a.strip() == REFUSAL or b.strip() == REFUSAL:
            unavailable.append(sid)
            continue
        if min(len(a.split()), len(b.split())) < 250:
            raise ValueError('A short source response needs separate review')
        pair = pairwise[sid]
        ratings = [depth[(sid, task)] for task in tasks]
        if (pair.get('status') != 'ok' or pair.get('task') != 'T5_vs_T5b' or
                any(row.get('status') != 'ok' for row in ratings)):
            raise ValueError('Incomplete saved judgment')
        direct = disposition(pair.get('raw_verdicts'))
        source_winner = {'CUED': 'cued', 'FREE': 'free', 'TIE': 'tie', 'ORDER_DISCORDANT': 'tie'}[direct]
        if pair.get('winner') != source_winner:
            raise ValueError('Saved author disposition differs')
        sums = []
        for row in ratings:
            values = [row['pds_' + field] for field in FIELDS]
            if any(type(value) is not int or not 1 <= value <= 5 for value in values):
                raise ValueError('Depth value is not an integer from 1 to 5')
            sums.append(sum(values))
        pds, length = direction(*sums), direction(len(a), len(b))
        totals['pairwise'][direct] += 1
        totals['pds'][pds] += 1
        totals['length'][length] += 1
        totals['pairwise_vs_pds']['unavailable' if direct == 'ORDER_DISCORDANT' else
                                  'same' if direct == pds else 'different'] += 1
    if unavailable != ['S10', 'S13']:
        raise ValueError('Source refusal disposition differs')
    print(json.dumps({'policy': 'nonlinear_public_comparator_summary_v1', 'planned_pairs': len(IDS),
                      'eligible_pairs': len(IDS) - len(unavailable), 'source_refusal_pairs': len(unavailable),
                      'totals': {key: dict(value) for key, value in totals.items()},
                      'source_sha256': PINS, 'human_reference_read': False, 'new_model_calls': 0},
                     sort_keys=True, indent=2))

if __name__ == '__main__':
    main()
