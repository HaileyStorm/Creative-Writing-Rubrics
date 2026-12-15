"""Add the matched French-poetry diagnostic to the selected benchmark index."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
PINS={'hbq-french-poetry-imagination-20261215/aggregate.json':'4f02950cc61943d4244def255d53b48e968cef4ffe3b53e2fb14921e2879e6c1',
      'hbq-french-poetry-imagination-20261215/independent-recount.json':'215b40d22ae7358192b401ca704c85d5afa206ab5d686f6d3b03d764f1614cb6'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--evaluation-root',required=True,type=Path);root=p.parse_args().evaluation_root.resolve()
    previous=json.loads(subprocess.run([sys.executable,str(root/'competitor-interim-20261214/benchmark_index_v14.py'),
                                        '--evaluation-root',str(root)],check=True,capture_output=True).stdout)
    if previous['schema']!='cwr_selected_competitor_index_v14':raise ValueError('Previous index differs')
    records={}
    for name,pin in PINS.items():
        raw=(root/name).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('Source changed: '+name)
        records[name]=json.loads(raw)
    a=records['hbq-french-poetry-imagination-20261215/aggregate.json']
    r=records['hbq-french-poetry-imagination-20261215/independent-recount.json']
    if (a['cases_planned'],a['first_case_held'],a['matched_reader_means'],r['matched'],r['strict_pairs'],r['human_ties'])!=(20,1,19,19,162,9):
        raise ValueError('Coverage differs')
    for method, counts in r['pair_partitions'].items():
        x=a['methods'][method]
        if (x['correct'],x['ties'],x['opposite'])!=(counts['correct'],counts['tie'],counts['opposite']):
            raise ValueError('Partition differs: '+method)
        if sum(counts.values())!=162 or abs(x['pair_accuracy']-(counts['correct']+counts['tie']/2)/162)>1e-12 or abs(x['spearman']-r['spearman'][method])>1e-12:
            raise ValueError('Credit or correlation differs: '+method)
    result={'schema':'cwr_selected_competitor_index_v15','base_index_v14':previous,
            'additional_sources':{name:{'sha256':pin} for name,pin in PINS.items()},
            'french_poetry_imagination':a,'scale_recount':r['score_distributions'],
            'scope':'Selected source-bound comparisons; reader imagination is not full poetry quality.'}
    sys.stdout.buffer.write((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
if __name__=='__main__':main()
