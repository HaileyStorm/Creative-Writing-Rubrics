"""Aggregate the prespecified matched SNaC comparison, without emitting text."""
import argparse, hashlib, json, random, statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = {'CharE', 'RefE', 'SceneE', 'InconE'}
sha = lambda b: hashlib.sha256(b).hexdigest()

def read(path, pin):
    raw = path.read_bytes()
    if sha(raw) != pin: raise ValueError('Input changed: ' + str(path))
    return raw

def spans(text, quotes):
    """Union only uniquely locatable exact strings; report unusable quotes."""
    chars = set(); counts = Counter()
    for quote in quotes:
        counts['total'] += 1
        if not isinstance(quote, str) or not quote:
            counts['invalid'] += 1; continue
        first = text.find(quote)
        if first < 0: counts['missing'] += 1; continue
        # str.count misses overlapping matches; explicit find does not.
        if text.find(quote, first + 1) >= 0: counts['ambiguous'] += 1; continue
        counts['unique'] += 1
        chars.update(range(first, first + len(quote)))
    return chars, counts

def metrics(gold, predicted):
    if not gold: raise ValueError('Empty reference')
    overlap = len(gold & predicted)
    precision = overlap / len(predicted) if predicted else 0.0
    recall = overlap / len(gold)
    f1 = 2 * overlap / (len(gold) + len(predicted))
    return {'precision': precision, 'recall': recall, 'f1': f1}

def interval(differences):
    rng = random.Random(20261215)
    n = len(differences)
    samples = sorted(sum(differences[rng.randrange(n)] for _ in range(n))/n for _ in range(10000))
    return [samples[249], samples[9749]]

def summarize(cases, minimum_votes=1):
    rows = []; counts = Counter(); classes = Counter(); classified = {'cwr': Counter(), 'direct': Counter(), 'all_marked': Counter()}
    categories = Counter(); quote_counts = {'cwr': Counter(), 'direct': Counter()}
    for case in cases:
        text = case['text']; p = case['prediction']; errors = case['errors']
        categories.update(x['error_type'] for x in errors)
        marked = [x['span'] for x in errors if x['error_type'] in MAIN and x['votes'] >= minimum_votes]
        human, hc = spans(text, marked)
        is_marked = bool(marked)
        classes['marked' if is_marked else 'unmarked'] += 1
        labels = {'cwr': p['cwr_mark'], 'direct': None if p['direct_coherence'] is None else p['direct_coherence'] <= 3, 'all_marked': True}
        for name, value in labels.items():
            if value is None: classified[name]['abstain'] += 1
            else: classified[name][('marked' if is_marked else 'unmarked') + ('_correct' if value == is_marked else '_incorrect')] += 1
        cwr, cc = spans(text, p['cwr_no_quotes']); direct, dc = spans(text, p['direct_quotes'])
        quote_counts['cwr'].update(cc); quote_counts['direct'].update(dc)
        if not marked: counts['no_reference_mark'] += 1; continue
        if hc['missing'] or hc['ambiguous'] or hc['invalid']:
            counts['ambiguous_or_missing_reference'] += 1; continue
        if not human: counts['no_usable_reference'] += 1; continue
        counts['eligible'] += 1
        rows.append({'cwr': metrics(human,cwr), 'direct': metrics(human,direct),
                     'whole_segment': metrics(human,set(range(len(text)))),
                     'marked_fraction': len(human)/len(text),
                     'cwr_has_quote': bool(cwr), 'direct_has_quote': bool(direct)})
    result = {'total': len(cases), 'minimum_votes': minimum_votes, 'exclusions_and_eligible': dict(counts),
              'segment_classes': dict(classes), 'classification': {k:dict(v) for k,v in classified.items()},
              'annotation_categories_all_votes': dict(categories), 'quote_occurrences': {k:dict(v) for k,v in quote_counts.items()}}
    if rows:
        result['macro'] = {name:{metric:statistics.mean(row[name][metric] for row in rows) for metric in ('precision','recall','f1')} for name in ('cwr','direct','whole_segment')}
        result['mean_marked_fraction'] = statistics.mean(x['marked_fraction'] for x in rows)
        result['case_quote_coverage'] = {name:sum(x[name+'_has_quote'] for x in rows) for name in ('cwr','direct')}
        result['paired_differences'] = {}
        for other in ('direct','whole_segment'):
            delta = [x['cwr']['f1']-x[other]['f1'] for x in rows]
            result['paired_differences']['cwr_minus_'+other] = {'mean': statistics.mean(delta), 'bootstrap_95_percentile': interval(delta)}
        if minimum_votes == 1:
            result['screen'] = 'insufficient' if len(rows)<18 else ('pass' if all(result['paired_differences']['cwr_minus_'+other]['mean'] >= .05 for other in ('direct','whole_segment')) else 'fail')
    elif minimum_votes == 1:
        result['screen'] = 'insufficient'
    return result

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--predictions-sha256', required=True); ap.add_argument('--references-sha256', required=True); args = ap.parse_args()
    predictions = json.loads(read(ROOT/'predictions-v1.private.json', args.predictions_sha256))
    refs = json.loads(read(ROOT/'references-v1.private.json', args.references_sha256))
    if refs.get('predictions_sha256') != args.predictions_sha256 or len(refs['cases']) != 24 or len(predictions['cases']) != 24: raise ValueError('Input binding differs')
    cases = []
    for index, (p,r) in enumerate(zip(predictions['cases'], refs['cases']), 1):
        for key in ('ordinal','summary_key_sha256','segment_key_sha256','segment_sha256'):
            if p[key] != r[key]: raise ValueError('Pairing differs')
        if p['ordinal'] != index: raise ValueError('Order differs')
        text = read(ROOT/f'reserved-v1/case-{index:03d}/segment.txt', p['segment_sha256']).decode('utf8')
        cases.append({'text':text, 'prediction':p, 'errors':r['errors']})
    output = {'policy':'snac_overlap_analysis_v1', 'predictions_sha256':args.predictions_sha256,
              'references_sha256':args.references_sha256, 'primary':summarize(cases), 'votes_at_least_2':summarize(cases,2),
              'method':'Equal-summary macro overlap of Python Unicode code-point intervals against released marks; no-quote precision and F1 are zero.',
              'limits':'Unmarked does not mean correct; vote semantics, source exposure, reconstruction and shared raters limit interpretation. Conditional paired bootstrap is not population uncertainty.'}
    raw = (json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with (ROOT/'analysis-v1.json').open('xb') as f: f.write(raw)
    print(json.dumps({'analysis_sha256':sha(raw), 'primary':output['primary']}))

if __name__ == '__main__': main()
