"""Compare fixed saved TTCW text metrics and HBQ on already-open references."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import sys

root = Path(sys.argv[2])
prior = Path(sys.argv[1])
def read(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('Changed input: ' + path.name)
    return json.loads(raw)
old = read(prior, '4c68971294cdac2696cd39e4161c7cf02e764fe1741978661966aafd264aecf8')
texts = read(root/'ttcw-texts.json', 'd06176cb51235a635381373570069adaacf128c2cbe712cfaa0a8cef3d9ebe4a')
metrics = read(root/'ttcw-metrics.json', 'bbf5239c2c892d9142a4aed57f9c56f4a971ac32f09ad3825ca76be4ce3d50cf')
by_hash = defaultdict(list)
for story in texts:
    if not isinstance(story['content'], str): raise ValueError('Non-text source')
    by_hash[sha256(story['content'].encode('utf-8')).hexdigest()].append(story)
by_id = {story['story_id']: story for story in metrics}
if len(by_id) != len(metrics) or len(metrics) != 48 or len(texts) != 48:
    raise ValueError('Metric inventory mismatch')
rows = {}
for row in old['features_and_existing_targets']:
    matches = by_hash[row['source_sha256']]
    if len(matches) != 1: raise ValueError('Text join is missing or ambiguous')
    story = matches[0]
    metric = by_id.get(story['story_id'])
    if metric is None or metric['story_idx'] != story['story_idx']:
        raise ValueError('Metric identity mismatch')
    value = metric['coherence_analysis']['local_coherence_embeddings']
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError('Selected coherence metric is missing or non-finite')
    rows[row['story_id']] = {'plot': row['plot'], 'human': Fraction(str(row['expert_mean'])),
        'hbq': Fraction(str(row['saved_scores']['hbq'])),
        'ttr': Fraction(row['TTR_rational']['numerator'], row['TTR_rational']['denominator']),
        'coherence': Fraction(str(value))}
if len(rows) != 29: raise ValueError('Unexpected saved cohort')

def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [Fraction() for _ in values]
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[i]] == values[order[j]]: j += 1
        rank = Fraction(i + 1 + j, 2)
        for k in order[i:j]: result[k] = rank
        i = j
    return result

def spearman(x, y):
    a, b = ranks(x), ranks(y)
    am, bm = sum(a)/len(a), sum(b)/len(b)
    numerator = sum((u-am)*(v-bm) for u,v in zip(a,b))
    denominator = math.sqrt(float(sum((u-am)**2 for u in a)*sum((v-bm)**2 for v in b)))
    return float(numerator)/denominator if denominator else None

def direction(a, b): return (a > b) - (a < b)
def credit(a, b): return Fraction(1,2) if not a or not b else Fraction(a == b)

out = {}
for cohort, ids in old['cohort_membership'].items():
    if len(ids) != len(set(ids)) or not set(ids) <= rows.keys(): raise ValueError('Cohort mismatch')
    selected = [rows[i] for i in ids]
    groups = defaultdict(list)
    for row in selected: groups[row['plot']].append(row)
    points = {k: Fraction() for k in ('hbq','ttr','coherence')}
    plot_averages = {k: [] for k in points}
    ties = {k: 0 for k in points}
    pairs = reference_ties = 0
    for group in groups.values():
        sub = {k: Fraction() for k in points}; count = 0
        for a,b in combinations(group,2):
            pairs += 1; count += 1
            human = direction(a['human'],b['human']); reference_ties += human == 0
            for key in points:
                pred = direction(a[key],b[key]); ties[key] += pred == 0
                c = credit(pred,human); points[key] += c; sub[key] += c
        if count:
            for key in points: plot_averages[key].append(sub[key]/count)
    if pairs != (22 if len(ids)==28 else 23): raise ValueError('Unexpected pair count')
    out[cohort] = {'stories':len(ids), 'plots':len(groups), 'pair_bearing_plots':len(plot_averages['hbq']),
        'within_plot_pairs':pairs, 'reference_ties':reference_ties,
        'methods': {key: {'spearman_expert_mean':spearman([r[key] for r in selected],[r['human'] for r in selected]),
                    'pair_pooled_credit':float(points[key]/pairs),
                    'equal_plot_credit':float(sum(plot_averages[key],Fraction())/len(plot_averages[key])),
                    'prediction_ties':ties[key]} for key in points}}
    if points['hbq'] != (20 if len(ids)==28 else 21): raise ValueError('Prior HBQ pair result differs')
result = {'policy':'ttcw_precomputed_adjacent_coherence_v1', 'cohorts':out,
          'joined_prior_stories':len(rows), 'public_stories_and_metric_records':48,
          'input_sha256': {'prior':'4c68971294cdac2696cd39e4161c7cf02e764fe1741978661966aafd264aecf8',
             'public_texts':'d06176cb51235a635381373570069adaacf128c2cbe712cfaa0a8cef3d9ebe4a',
             'public_metrics':'bbf5239c2c892d9142a4aed57f9c56f4a971ac32f09ad3825ca76be4ce3d50cf'},
          'limitations':'Post-hoc selected overlapping cohorts; expert binary-criterion means rather than direct preference, shared plots/assessors, derived metric provenance and model context differ. Adjacent similarity is not overall quality. No independent validation, causality or superiority claim.'}
raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
print(json.dumps({'sha256':sha256(raw).hexdigest(), 'result':result},sort_keys=True))
