from hashlib import sha256
from pathlib import Path
import json,sys
PIN='a66c7a370e2627695ca8f8f1e23269f17b961bc4b99a6b055e271d17b3919587'
def main():
 if len(sys.argv)!=3:raise SystemExit('usage: project_saturation.py INPUT OUTPUT')
 raw=Path(sys.argv[1]).read_bytes()
 if sha256(raw).hexdigest()!=PIN:raise ValueError('source mismatch')
 src=json.loads(raw)
 if src['cases']!=51 or src['criteria']!=178:raise ValueError('scope mismatch')
 keys=('all_51_yes','all_51_no','all_51_na','all_51_ca','yes_only_with_at_least_40_assessed','no_only_with_at_least_40_assessed')
 out={'policy':'psychdepth_saturation_public_v1','private_aggregate_sha256':PIN,'cases':51,'criteria':178,
      'criterion_lists':{key:src[key] for key in keys},'limits':src['limits']}
 data=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
 with Path(sys.argv[2]).open('xb') as f:f.write(data)
 print(sha256(data).hexdigest())
if __name__=='__main__':main()
