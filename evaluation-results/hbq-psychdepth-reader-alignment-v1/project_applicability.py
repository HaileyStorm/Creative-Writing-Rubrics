"""Project a private applicability census into aggregate-only public data."""
from hashlib import sha256
from pathlib import Path
import json,sys

def main():
    if len(sys.argv)!=3:raise SystemExit('usage: project_applicability.py INPUT OUTPUT')
    raw=Path(sys.argv[1]).read_bytes()
    if sha256(raw).hexdigest()!='b09de7b9da81ce29f9424f52a9bcdeb52d319f8f60dce0fb42b7722ddca7f377':raise ValueError('source mismatch')
    src=json.loads(raw)
    if src['selected_cases']!=51 or src['same_premise_pairs']!=110 or src['pairs_with_one_or_more_na_differences']!=109:raise ValueError('unexpected scope')
    out={'policy':'psychdepth_applicability_public_summary_v1', 'source_sha256':sha256(raw).hexdigest(),
      'cases':src['selected_cases'],'same_premise_pairs':src['same_premise_pairs'],
      'pairs_with_applicability_difference':src['pairs_with_one_or_more_na_differences'],
      'pair_difference_count_distribution':src['difference_count_per_pair'],
      'most_frequent_differences':src['criterion_counts'][:10],
      'limitations':['Prior-exposed, selected 51-case development snapshot; counts are report-visible states, not verified errors.',
       'Pairs share stories and premises and overlap across criteria, so counts are not independent.',
       'Reasons for applicability are not independently assessed; no human outcomes, CWR improvement, causal or promotion claims.']}
    encoded=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
    with Path(sys.argv[2]).open('xb') as f:f.write(encoded)
    print(sha256(encoded).hexdigest())
if __name__=='__main__':main()
