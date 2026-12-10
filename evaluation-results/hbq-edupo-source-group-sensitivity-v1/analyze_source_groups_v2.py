"""Describe historical comparator association within EduPo source groups.

Input is the pinned public all5.tsv; output is aggregate-only, with no poems,
individual scores or identifiers. No CWR scores or new model calls are used.
"""
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sys

PIN = 'a196f9124590f9dbf144ed86746045b80713b22a'
TARGET = 'Human-Overall-Imp'
METHODS = ('ChatGPT-Semantics', 'Known-word proxy (1 - Rules-Unknown-words)')

def pearson(xs, ys):
    if len(xs) != len(ys) or len(xs) < 2: return None
    mx, my = math.fsum(xs)/len(xs), math.fsum(ys)/len(ys)
    dx, dy = [x-mx for x in xs], [y-my for y in ys]
    denom = math.sqrt(math.fsum(x*x for x in dx) * math.fsum(y*y for y in dy))
    return None if denom == 0 else math.fsum(x*y for x,y in zip(dx,dy))/denom

def pair_credit(rows, method):
    strict = ties = score_ties = agree = reverse = 0
    for i, a in enumerate(rows):
        for b in rows[i+1:]:
            h = (a[TARGET] > b[TARGET]) - (a[TARGET] < b[TARGET])
            m = (a[method] > b[method]) - (a[method] < b[method])
            if not h: ties += 1; continue
            strict += 1
            if not m: score_ties += 1
            elif h == m: agree += 1
            else: reverse += 1
    return {'strict_reference_pairs':strict, 'reference_ties':ties, 'agree':agree,
            'reverse':reverse, 'model_ties':score_ties,
            'half_tie_credit': None if not strict else (agree+score_ties/2)/strict}

def main():
    if len(sys.argv) != 3: raise SystemExit('Usage: analyze_source_groups.py all5.tsv NEW_OUTPUT.json')
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() != PIN:
        raise ValueError('Pinned source blob differs')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t')
    if len(set(reader.fieldnames)) != len(reader.fieldnames) or not {'filename','system',TARGET,'ChatGPT-Semantics','Rules-Unknown-words'}.issubset(reader.fieldnames):
        raise ValueError('Unexpected columns')
    groups = defaultdict(list); filenames = set()
    for row in reader:
        filename = row['filename'].replace('\\','/').rsplit('/',1)[-1]
        if filename in filenames or None in row or not row['system']: raise ValueError('Duplicate or malformed row')
        filenames.add(filename)
        values = {TARGET:float(row[TARGET]), 'ChatGPT-Semantics':float(row['ChatGPT-Semantics']),
                  'Known-word proxy (1 - Rules-Unknown-words)':1-float(row['Rules-Unknown-words'])}
        if not all(math.isfinite(x) for x in values.values()): raise ValueError('Nonfinite value')
        groups[row['system']].append(values)
    if len(filenames) != 100 or len(groups) != 5 or any(len(v) != 20 for v in groups.values()):
        raise ValueError('Unexpected source group geometry')
    rows = [r for group in groups.values() for r in group]
    overall = {}; centered = {}; within = {}; pooled_pairs = {}
    for method in METHODS:
        overall[method] = pearson([r[method] for r in rows], [r[TARGET] for r in rows])
        centered_x = []; centered_y = []
        for group in groups.values():
            xmean = math.fsum(r[method] for r in group)/len(group)
            ymean = math.fsum(r[TARGET] for r in group)/len(group)
            centered_x.extend(r[method]-xmean for r in group)
            centered_y.extend(r[TARGET]-ymean for r in group)
        centered[method] = pearson(centered_x, centered_y)
        within[method] = {name:{'n':len(group), 'pearson':pearson([r[method] for r in group], [r[TARGET] for r in group]),
                                  'pair_credit':pair_credit(group,method)} for name,group in sorted(groups.items())}
        counts = Counter()
        for group in groups.values():
            p = pair_credit(group,method)
            counts.update({key:p[key] for key in ('strict_reference_pairs','reference_ties','agree','reverse','model_ties')})
        pooled_pairs[method] = dict(counts)
        pooled_pairs[method]['half_tie_credit'] = (counts['agree']+counts['model_ties']/2)/counts['strict_reference_pairs'] if counts['strict_reference_pairs'] else None
    result = {'policy':'edupo_source_group_descriptive_v2', 'source_blob_git_sha1':PIN,
              'cases':len(rows), 'source_groups':{name:len(v) for name,v in sorted(groups.items())},
              'reference':'Human-Overall-Imp', 'methods':list(METHODS), 'pooled_pearson':overall,
              'source_centered_pearson':centered, 'within_source':within, 'pooled_within_source_pair_credit':pooled_pairs,
              'definition':'Known-word proxy is 1 minus the table unknown-word value, so higher indicates fewer unknown words; source-centered Pearson subtracts each source group mean from both variables. Within-source pair credit excludes human ties and gives model ties half credit.',
              'limits':['Post-hoc descriptive analysis of exposed published data, not independent confirmation or CWR evaluation.',
                        'One expert supplied overall impression; poems and scores may share generators, prompts and author context.',
                        'Undefined correlations remain null. Source grouping is observational, not a causal control.',
                        'Source table, not historical annotator presentation or individual scorer provenance, is verified.']}
    with Path(sys.argv[2]).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))

if __name__ == '__main__': main()
