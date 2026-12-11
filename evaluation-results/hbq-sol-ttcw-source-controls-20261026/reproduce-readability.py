"""Compare two saved text features on the previously opened fixed TTCW cohorts."""
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

import argparse
parser = argparse.ArgumentParser(description="Reproduce fixed TTCW readability associations")
parser.add_argument("--texts", type=Path, required=True)
parser.add_argument("--metrics", type=Path, required=True)
parser.add_argument("--features", type=Path, required=True)
args = parser.parse_args()
TEXTS, METRICS, PRIVATE = args.texts.resolve(), args.metrics.resolve(), args.features.resolve()
if len({TEXTS, METRICS, PRIVATE}) != 3:
    raise ValueError("Inputs must be distinct files")
PINS = {TEXTS: "d06176cb51235a635381373570069adaacf128c2cbe712cfaa0a8cef3d9ebe4a",
        METRICS: "bbf5239c2c892d9142a4aed57f9c56f4a971ac32f09ad3825ca76be4ce3d50cf",
        PRIVATE: "4c68971294cdac2696cd39e4161c7cf02e764fe1741978661966aafd264aecf8"}
def sha(x): return hashlib.sha256(x).hexdigest()
def ranks(values):
    positions=sorted(range(len(values)),key=values.__getitem__); out=[0.0]*len(values); i=0
    while i<len(values):
        j=i+1
        while j<len(values) and values[positions[j]]==values[positions[i]]: j+=1
        for k in positions[i:j]: out[k]=(i+1+j)/2
        i=j
    return out
def rho(a,b):
    x,y=ranks(a),ranks(b); xm,ym=sum(x)/len(x),sum(y)/len(y)
    num=sum((p-xm)*(q-ym) for p,q in zip(x,y))
    den=math.sqrt(sum((p-xm)**2 for p in x)*sum((q-ym)**2 for q in y))
    return num/den if den else None
def main():
    raw={p:p.read_bytes() for p in PINS}
    for p,h in PINS.items():
        if sha(raw[p])!=h: raise ValueError('Source hash differs')
    texts=json.loads(raw[TEXTS]); metrics=json.loads(raw[METRICS]); old=json.loads(raw[PRIVATE])
    by_text=defaultdict(list); by_id=defaultdict(list)
    for row in texts: by_text[sha(row['content'].encode('utf-8'))].append(row)
    for row in metrics: by_id[row['story_id']].append(row)
    records={}
    for row in old['features_and_existing_targets']:
        found=by_text[row['source_sha256']]
        if len(found)!=1: raise ValueError('Text match not unique')
        source=found[0]; candidates=by_id[source['story_id']]
        if len(candidates)!=1 or candidates[0]['story_idx']!=source['story_idx']: raise ValueError('Metric identity differs')
        m=candidates[0]
        values={'hbq':row['saved_scores']['hbq'], 'flesch':m['readability_metrics']['flesch_reading_ease'],
                'sentence_length':m['stylistic_analysis']['linguistic_metrics']['average_sentence_length'],
                'reference':row['expert_mean']}
        if any(type(v) not in (int,float) or not math.isfinite(v) for v in values.values()): raise ValueError('Invalid numeric value')
        if row['story_id'] in records: raise ValueError('Duplicate original ID')
        records[row['story_id']]={**values,'plot':row['plot']}
    result={}
    for name, ids in old['cohort_membership'].items():
        if len(ids)!=len(set(ids)) or not set(ids)<=records.keys(): raise ValueError('Cohort membership differs')
        cohort=[records[i] for i in ids]; ref=[r['reference'] for r in cohort]
        result[name]={'stories':len(cohort),'plots':len({r['plot'] for r in cohort}),
                      'expert_spearman':{k:rho([r[k] for r in cohort],ref) for k in ('hbq','flesch','sentence_length')},
                      'feature_hbq_spearman':{k:rho([r[k] for r in cohort],[r['hbq'] for r in cohort]) for k in ('flesch','sentence_length')}}
    if (result['all_five_28']['stories'],result['HBQ_numeric_29']['stories'])!=(28,29): raise ValueError('Unexpected cohort')
    for name, expected in [('all_five_28',0.7119170412541377),('HBQ_numeric_29',0.6862598695958416)]:
        if abs(result[name]['expert_spearman']['hbq']-expected)>1e-12: raise ValueError('Existing association not reproduced')
    out={'policy':'ttcw_saved_readability_comparison_v1','cohorts':result,'matched_source_stories':len(records),
         'source_sha256':{'ttcw-texts.source.json':PINS[TEXTS], 'ttcw-metrics.source.json':PINS[METRICS], 'private-features.json':PINS[PRIVATE]},
         'direction':'Raw higher-feature association; no preference direction or sign reversal selected.',
         'limitations':'Retrospective selected and plot-clustered development data. Author metrics were not independently recomputed; correlation does not establish quality, causal effects, precision or superiority.'}
    data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    sys.stdout.buffer.write(data)
if __name__=='__main__': main()
