"""Project verdicts from the two retained invented-outline responses."""
import argparse, collections, hashlib, json
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('live',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    expected={'x':'0d2904e067174274f3bcfa512d510873e840b6a6e3505bfe178381d72dbf2b51',
              'y':'931f1535a6cfd202091ef98ab5f5cfcde803b59efe18af19ae81e892a6f0821e'}
    verdicts={}
    for arm in ('x','y'):
        directory=a.live/arm
        provider=json.loads((directory/'provider.json').read_bytes())
        path=(directory/provider['provider_artifacts']['codex_message']['path']).resolve(strict=True)
        if not path.is_relative_to(directory.resolve()): raise ValueError('Response path escapes run')
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected[arm]: raise ValueError('Response changed')
        rows=json.loads(raw)['answers']
        by_case={r['case']:r['verdict'] for r in rows}
        if len(rows)!=6 or set(by_case)!=set('ABCDEF'): raise ValueError('Unexpected answers')
        verdicts[arm]=by_case
    result={'policy':'invented_outline_arc_rate_diagnostic_v1','cases':6,'requests':2,
        'condition_x':'existing arc-rate question','condition_y':'proposed outline-specific pacing question',
        'response_sha256':expected,'verdicts':verdicts,
        'counts':{arm:dict(sorted(collections.Counter(rows.values()).items())) for arm,rows in verdicts.items()},
        'limitation':'Synthetic diagnostic, one request per wording; no human-reference validation or canonical score change.'}
    a.output.write_bytes((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
    print(hashlib.sha256(a.output.read_bytes()).hexdigest())
if __name__=='__main__': main()
