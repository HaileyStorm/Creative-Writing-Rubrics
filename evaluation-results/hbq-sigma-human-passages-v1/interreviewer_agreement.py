"""Within-passage human rating agreement on the previously opened Sigma panel.

The calculations do not link reviewer names between passages. Cluster intervals
resample the five selected prompts; they are descriptive and highly unstable.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import math
import sys
import recount as prior

FREEZE = '0068e0159fad863c0ff0defb1c27b861f86f2a6a5b9edb681dbd9e08f53ac8d1'
ANALYSIS = 'a9e896ceddddab3ba9f372e75febfdce7b6adff1839a2ad39be1f3fdf208527f'
SCALE = tuple(x/2 for x in range(2, 11))


def load_pinned(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'Unexpected bytes: {path.name}')
    return json.loads(raw)


def summarize(groups):
    counts = Counter()
    exact = 0
    linear = 0
    pairs = 0
    for group in groups:
        for ratings in group:
            counts.update(ratings)
            for a, b in combinations(ratings, 2):
                pairs += 1
                exact += a == b
                linear += abs(a-b)/4
    total = sum(counts.values())
    observed_exact = exact/pairs
    observed_distance = linear/pairs
    expected_exact = sum((counts[x]/total)**2 for x in SCALE)
    expected_distance = sum((counts[x]/total)*(counts[y]/total)*abs(x-y)/4 for x in SCALE for y in SCALE)
    return {'reviewer_pairs':pairs, 'exact_agreement':observed_exact,
            'mean_absolute_rating_difference':observed_distance*4,
            'linear_weighted_agreement':1-observed_distance,
            'nominal_fleiss_kappa':(observed_exact-expected_exact)/(1-expected_exact) if expected_exact < 1 else None,
            'linear_weighted_chance_corrected_agreement':1-observed_distance/expected_distance if expected_distance else None}


def percentile(values, p):
    values = sorted(v for v in values if v is not None)
    if not values:
        return None
    index = (len(values)-1)*p
    lo = math.floor(index)
    hi = math.ceil(index)
    return values[lo] + (values[hi]-values[lo])*(index-lo)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('study_directory', type=Path)
    args = parser.parse_args()
    HERE = args.study_directory.resolve()
    plan = load_pinned(HERE/'frozen-development-v1/plan.json', prior.PLAN_SHA)
    freeze = load_pinned(HERE/'predictions-freeze-v1.json', FREEZE)
    earlier = load_pinned(HERE/'alignment-aggregate-v1.json', ANALYSIS)
    cases = prior.validate(plan, freeze)
    if any(c['disposition'] != 'completed' for c in cases):
        raise ValueError('Expected complete selected panel')
    wanted = {c['response_id']: c for c in cases}
    source = (HERE/'source-test.jsonl').read_bytes()
    if sha256(source).hexdigest() != prior.SOURCE_SHA:
        raise ValueError('Reference source differs')
    by_id = {}
    for line in source.splitlines():
        item = json.loads(line)
        identity = item['response_id']
        if identity not in wanted:
            continue
        expected = wanted[identity]
        passage = item['response_text'].encode('utf8')
        if (identity in by_id or item['prompt_id'] != expected['prompt_id'] or item['writer'] != expected['writer']
                or {'bytes':len(passage), 'sha256':sha256(passage).hexdigest()} != expected['artifact']):
            raise ValueError('Selected passage identity differs')
        reviews = item['human_reviews']
        ids = [r.get('reviewer') for r in reviews]
        if len(reviews) != 5 or any(not isinstance(x,str) or not x for x in ids) or len(set(ids)) != 5:
            raise ValueError('Expected five distinct reviewer labels per passage')
        by_id[identity] = {d:[prior.value(r.get(d)) for r in reviews] for d in prior.DIMENSIONS}
        if any(x is None for values in by_id[identity].values() for x in values):
            raise ValueError('Missing rating in selected panel')
    if set(by_id) != set(wanted):
        raise ValueError('Selected references missing')
    dimensions = {}
    for d in prior.DIMENSIONS:
        groups = [[by_id[c['response_id']][d] for c in cases if c['prompt_id']==g]
                  for g in sorted({c['prompt_id'] for c in cases})]
        if len(groups)!=5 or any(len(g)!=5 for g in groups):
            raise ValueError('Expected five prompt groups of five passages')
        dist=Counter(str(v) for group in groups for item in group for v in item)
        if dict(dist)!=earlier['results']['human_rating_distributions'][d]:
            raise ValueError('Published-source rating distribution does not reproduce')
        result=summarize(groups)
        boots=[summarize([groups[i] for i in sample]) for sample in product(range(5),repeat=5)]
        for key in ('exact_agreement','linear_weighted_agreement','nominal_fleiss_kappa','linear_weighted_chance_corrected_agreement'):
            vals=[b[key] for b in boots]
            result[key+'_prompt_cluster_percentile_interval']=[percentile(vals,.025),percentile(vals,.975)]
            result[key+'_undefined_bootstrap_samples']=sum(v is None for v in vals)
        dimensions[d]=result
    out={'policy':'sigma_within_passage_reviewer_agreement_v1','freeze_sha256':FREEZE,
         'source_sha256':prior.SOURCE_SHA,'prior_aggregate_sha256':ANALYSIS,
         'passages':25,'prompt_groups':5,'reviewer_labels_per_passage':5,'dimensions':dimensions,
         'method':'Each passage contributes its ten unordered pairs of reviewer ratings. Linear disagreement is absolute rating difference divided by four. Chance-corrected coefficients compare observed disagreement with independent draws from the pooled marginal rating frequencies; nominal is Fleiss kappa. The percentile intervals enumerate all 5^5 equally likely resamples of the five prompt groups.',
         'limitations':'Source-reported human ratings; actual reviewer identities, independence, qualifications and presentations are not independently verified. The source labels are paired only within each passage, not assumed stable across passages. Exact agreement and kappa treat half-point values as categories; linear weighting treats equal numerical differences as equal. Raters, passages and prompts can be dependent; five prompt clusters yield unstable intervals and do not establish population generalization or a human performance ceiling. Overall incorporates other dimensions. No model or human label was generated.'}
    raw=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf8')
    sys.stdout.buffer.write(raw)


if __name__=='__main__':
    main()
