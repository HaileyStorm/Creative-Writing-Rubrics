"""Project the source-bound synthetic refrain aggregate without story text."""
import argparse,hashlib,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('source',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
raw=args.source.read_bytes()
if hashlib.sha256(raw).hexdigest()!='1cc07ee61405580166e8b0a40e15fb7f40a519fc924d020a87c4b45c08b2de3c':raise ValueError('Source aggregate differs')
source=json.loads(raw)
if source['completed_cases']!=6 or source['planned_pairs']!=3 or source['run_status']!='completed':raise ValueError('Incomplete study')
out={key:source[key] for key in ('policy','completed_cases','planned_pairs','score_comparisons','pairs','transition_counts','limits')}
out['source_aggregate_sha256']=hashlib.sha256(raw).hexdigest()
data=(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
with args.output.open('xb') as f:f.write(data)
print(hashlib.sha256(data).hexdigest())
