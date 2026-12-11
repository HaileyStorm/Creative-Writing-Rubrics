"""Independently cross-check ranks and descriptive text-feature associations."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys


def spearman(x, y):
    # Rank by counting smaller and equal values, independently of the primary
    # analyzer's sorting-based rank assignment.
    def ranks(values):
        return [1 + sum(v < x for v in values) + (sum(v == x for v in values)-1)/2
                for x in values]
    a, b = ranks(x), ranks(y)
    am, bm = sum(a)/len(a), sum(b)/len(b)
    numerator = sum((u-am)*(v-bm) for u,v in zip(a,b))
    denominator = math.sqrt(sum((u-am)**2 for u in a)*sum((v-bm)**2 for v in b))
    if not denominator: raise ValueError('Constant rank input')
    return numerator/denominator

root = Path(sys.argv[2])
old_path = Path(sys.argv[1])
def load(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest: raise ValueError('Input changed')
    return json.loads(raw)
old = load(old_path, '4c68971294cdac2696cd39e4161c7cf02e764fe1741978661966aafd264aecf8')
texts = load(root/'ttcw-texts.json', 'd06176cb51235a635381373570069adaacf128c2cbe712cfaa0a8cef3d9ebe4a')
metrics = load(root/'ttcw-metrics.json', 'bbf5239c2c892d9142a4aed57f9c56f4a971ac32f09ad3825ca76be4ce3d50cf')
prior = load(root/'ttcw-coherence-comparison-v1.json', 'd7517384275b64c334ddde041263020bd7e2c0ea0ed4687f27730befec17c772')
text_by_hash = {}
for row in texts:
    key = sha256(row['content'].encode('utf-8')).hexdigest()
    if key in text_by_hash: raise ValueError('Duplicate text')
    text_by_hash[key] = row
metric_by_id = {row['story_id']: row for row in metrics}
if len(metric_by_id) != len(metrics): raise ValueError('Duplicate metric ID')
records = {}
for row in old['features_and_existing_targets']:
    text = text_by_hash[row['source_sha256']]
    metric = metric_by_id[text['story_id']]
    if metric['story_idx'] != text['story_idx']: raise ValueError('Index mismatch')
    records[row['story_id']] = {'coherence':float(metric['coherence_analysis']['local_coherence_embeddings']),
        'human':float(row['expert_mean']), 'hbq':float(row['saved_scores']['hbq']),
        'ttr':row['TTR_rational']['numerator']/row['TTR_rational']['denominator'],
        'words':row['lexical_token_count']}
out = {}
for name, ids in old['cohort_membership'].items():
    selected = [records[i] for i in ids]
    series = lambda field: [r[field] for r in selected]
    rho = lambda a,b: spearman(series(a),series(b))
    expert = {method:rho(method,'human') for method in ('coherence','hbq','ttr')}
    for method, value in expert.items():
        if not math.isclose(value, prior['cohorts'][name]['methods'][method]['spearman_expert_mean'], abs_tol=1e-12):
            raise ValueError('Independent rank check differs')
    out[name] = {'stories':len(ids), 'expert_rank_correlations_reproduced':True,
                 'coherence_rank_correlations':{field:rho('coherence',field) for field in ('words','ttr','hbq')}}
raw=(json.dumps({'policy':'ttcw_coherence_feature_sensitivity_v1','cohorts':out,
    'prior_aggregate_sha256':'d7517384275b64c334ddde041263020bd7e2c0ea0ed4687f27730befec17c772',
    'limits':'Descriptive post-hoc associations on overlapping selected stories; no causal or independent-validation inference.'},indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
print(raw.decode());print('sha256',sha256(raw).hexdigest())
