"""Post-hoc comparison of unions/intersections of retained SNaC quote spans."""
from pathlib import Path
from collections import Counter
import argparse, hashlib, json, random, statistics

PRED = '1e39031a436429ad954d10869099617b3030d48b94260bd76ff6c06d4e9e1117'
REF = '4dc40f3d6552e780c3a6d26c884c42d83293544d3814a1209dfa0d2b555c3727'
MAIN = {'CharE', 'RefE', 'SceneE', 'InconE'}
def read(path, pin):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin: raise ValueError('Source mismatch: ' + path.name)
    return json.loads(raw)
def spans(text, quotes):
    chars = set(); invalid = False
    for quote in quotes:
        if not isinstance(quote,str) or not quote: invalid = True; continue
        start = text.find(quote)
        if start < 0 or text.find(quote,start+1) >= 0: invalid = True; continue
        chars.update(range(start,start+len(quote)))
    return chars, invalid
def metrics(gold, pred):
    overlap = len(gold & pred)
    return {'precision': overlap/len(pred) if pred else 0.0, 'recall': overlap/len(gold),
            'f1': 2*overlap/(len(gold)+len(pred))}
def interval(values):
    rng=random.Random(20261215); n=len(values)
    draws=sorted(sum(values[rng.randrange(n)] for _ in range(n))/n for _ in range(10000))
    return [draws[249],draws[9749]]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--study-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();root=args.study_root
    preds=read(root/'predictions-v1.private.json',PRED); refs=read(root/'references-v1.private.json',REF)
    if refs['predictions_sha256']!=PRED or len(preds['cases'])!=24 or len(refs['cases'])!=24: raise ValueError('Binding/coverage differs')
    rows=[]; exclusions=Counter()
    for i,(p,r) in enumerate(zip(preds['cases'],refs['cases'],strict=True),1):
        if p['ordinal']!=i or any(p[k]!=r[k] for k in ('ordinal','summary_key_sha256','segment_key_sha256','segment_sha256')): raise ValueError('Case mismatch')
        raw=(root/f'reserved-v1/case-{i:03d}/segment.txt').read_bytes()
        if hashlib.sha256(raw).hexdigest()!=p['segment_sha256']: raise ValueError('Segment mismatch')
        text=raw.decode('utf8'); marked=[x['span'] for x in r['errors'] if x['error_type'] in MAIN and x['votes']>=1]
        gold,invalid=spans(text,marked)
        if not marked: exclusions['no_mark']+=1; continue
        if invalid or not gold: exclusions['invalid_mark']+=1; continue
        c,_=spans(text,p['cwr_no_quotes']); d,_=spans(text,p['direct_quotes'])
        sources={'cwr':c,'direct':d,'union':c|d,'intersection':c&d,'whole_segment':set(range(len(text)))}
        rows.append({k:metrics(gold,v) for k,v in sources.items()})
    if len(rows)!=17 or exclusions!={'no_mark':5,'invalid_mark':2}: raise ValueError('Eligible set differs')
    macro={k:{m:statistics.mean(row[k][m] for row in rows) for m in ('precision','recall','f1')} for k in rows[0]}
    baseline=read(root/'analysis-v1.json','127cf918758cc97886c3f5ef20e657e6a711acb8bb325c745727e2550c9af952')['primary']['macro']
    for method in ('cwr','direct','whole_segment'):
        for metric in ('precision','recall','f1'):
            if abs(macro[method][metric]-baseline[method][metric])>1e-12: raise ValueError('Original result differs')
    differences={}
    for other in ('cwr','direct','whole_segment'):
        d=[row['union']['f1']-row[other]['f1'] for row in rows]
        differences[other]={'mean':statistics.mean(d),'bootstrap_95_percentile':interval(d),
                            'wins':sum(v>0 for v in d),'ties':sum(v==0 for v in d),'losses':sum(v<0 for v in d)}
    result={'policy':'snac_quote_union_development_v1','predictions_sha256':PRED,'references_sha256':REF,
            'planned_segments':24,'eligible_segments':17,'exclusions':dict(exclusions),'macro':macro,
            'union_minus':differences,'limits':'Post-hoc on exposed references; two calls; released marks are incomplete, pairs and raters may be dependent, and 17 selected eligible segments do not support generalization or promotion.'}
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as f:f.write(raw)
    print(json.dumps({'sha256':hashlib.sha256(raw).hexdigest(),'macro':macro,'union_minus':differences},sort_keys=True))
if __name__=='__main__': main()
