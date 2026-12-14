"""Add matched length and repetition controls to the exposed development sample."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent / 'nextchapter-coherence-20261214'
PINS = {
    ROOT / 'prepared-private-v1/plan.json': 'c0e9f6bf38da55d61b30a9ec94a36f1c7ad61afc34f88c4a18eb3ffc0cc10cb0',
    ROOT / 'predictions-private-v1.json': 'e40731c8e07b03c03aa7379a8331f55fec0ef50dd63c903e571536abe202aee5',
    STUDY / 'predictions-v1.private.json': 'a5b4dc12beb8e896119adf5c33103dd5772941b68b0fe570e76b39afdc4fe1da',
    STUDY / 'references-released_scalar_coherence_v1.private.json': '779199442f2f3c0dc0d3413858cf2fc95208d5fdd463710bc9f4e2885b051a67',
}

def load(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[path]: raise ValueError('Changed input: ' + path.name)
    return json.loads(raw)

def repetition(text):
    t = re.findall(r"\w+(?:['\u2019]\w+)?", text.casefold(), flags=re.UNICODE)
    windows = list(zip(t, t[1:], t[2:], t[3:]))
    if not windows: raise ValueError('Insufficient text')
    return Fraction(len(windows)-len(set(windows)), len(windows))

def main():
    plan = load(ROOT / 'prepared-private-v1/plan.json')['cases']
    new = load(ROOT / 'predictions-private-v1.json')['rows']
    base = load(STUDY / 'predictions-v1.private.json')['cases']
    refs = load(STUDY / 'references-released_scalar_coherence_v1.private.json')['cases']
    groups = defaultdict(list)
    for item, row in zip(plan, new, strict=True):
        p, r = base[row['original_ordinal']-1], refs[row['original_ordinal']-1]
        keys = ('case_id', 'population', 'context_ordinal', 'story_sha256', 'condition_sha256')
        if any(item[k] != row[k] or row[k] != p[k] or p[k] != r[k] for k in keys): raise ValueError('Input join differs')
        if row['coherence'] is None or p['direct'] is None or r['state'] != 'accepted': continue
        raw = (STUDY / 'inputs-private-v1' / item['story_path']).read_bytes()
        if sha256(raw).hexdigest() != item['story_sha256']: raise ValueError('Story changed')
        groups[row['population'], row['context_ordinal']].append({'target': Fraction(r['target']), 'words': len(raw.decode('utf8').split()), 'repeat': repetition(raw.decode('utf8'))})
    populations = {}
    for pop in ('crowdsource', 'inhouse'):
        scores = defaultdict(list); counts = Counter()
        for (panel, _), group in groups.items():
            if panel != pop: continue
            values = defaultdict(list)
            for a,b in combinations(group,2):
                ref = a['target'] - b['target']
                if not ref: counts['reference_ties'] += 1; continue
                counts['strict_pairs'] += 1
                for name, d in (('shorter', b['words']-a['words']), ('lower_repetition', b['repeat']-a['repeat'])):
                    q = ref*d
                    counts[name+('_correct' if q>0 else '_wrong' if q<0 else '_ties')] += 1
                    values[name].append(Fraction(1) if q>0 else Fraction(0) if q<0 else Fraction(1,2))
            for name,v in values.items(): scores[name].append(sum(v,Fraction())/len(v))
        populations[pop] = {'common_cases':sum(len(g) for (p,_),g in groups.items() if p==pop), 'counts':dict(counts),
                            'equal_context_credit':{k:float(sum(v,Fraction())/len(v)) for k,v in scores.items()}}
    result = {'policy':'loop_judge_development_controls_v1', 'source_sha256':{str(p.name):h for p,h in PINS.items()},
              'method':'Rank shorter whitespace-tokenized stories and lower repeated-four-word-window fraction higher; equally weight contexts.',
              'populations':populations}
    raw = (json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with (ROOT/'controls-v1.json').open('xb') as f: f.write(raw)
    print(raw.decode(),end='');print('sha256:',sha256(raw).hexdigest())

if __name__ == '__main__': main()
