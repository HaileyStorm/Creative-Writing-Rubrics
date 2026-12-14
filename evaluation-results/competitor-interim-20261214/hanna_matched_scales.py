"""Summarize matched HANNA model score scales without opening references."""
from collections import defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

VIS = Path(sys.argv[1]).resolve()
SOURCE = VIS/'hanna-sol61-serial-20261130/hanna-matched10-fixed-midpoint-20261202'
PIN = '028bcb0ecb1d5cf61b41f8a14cab17e728e20442caa11d1d22f8f58328d03de0'

def main():
    path = SOURCE/'midpoint.py'
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN: raise ValueError('Prior analyzer changed')
    sys.path.insert(0, str(SOURCE))
    m = runpy.run_path(str(path))
    args = SimpleNamespace(source_sha256=PIN, references=m['REFERENCE'])
    captured, report, items, sources, _ = m['preflight'](args)
    groups = defaultdict(list)
    for case, source in sources.items():
        value = m['model_scalars'](captured.read(*source['score']), captured.read(*source['terminal']), items[case])
        groups[items[case]['prompt_group_id']].append(value)
    captured.stable()
    values = [value for group in groups.values() for value in group]
    if len(values) != 10 or len(groups) != 7: raise ValueError('Matched cohort differs')
    def measure(name, low, high):
        scores = [v[name] for v in values]
        edge = Fraction(high-low, 10)
        return {'exact_floor': sum(v==low for v in scores), 'exact_ceiling': sum(v==high for v in scores),
                'near_floor_10pct': sum(v<=low+edge for v in scores),
                'near_ceiling_10pct': sum(v>=high-edge for v in scores),
                'all_story_pair_ties': sum(a==b for a,b in combinations(scores,2)),
                'same_prompt_pair_ties': sum(a[name]==b[name] for group in groups.values() for a,b in combinations(group,2)),
                'minimum': float(min(scores)), 'maximum': float(max(scores))}
    result = {'policy':'hanna_matched10_score_distribution_v1', 'planned_stories':12,
              'matched_stories':10, 'planned_prompt_groups':8, 'matched_prompt_groups':7,
              'same_prompt_pairs':sum(len(g)*(len(g)-1)//2 for g in groups.values()), 'all_story_pairs':45,
              'source_analysis_sha256':m['REPORT_SHA'], 'source_study_sha256':m['STUDY_SHA'],
              'cwr_0_to_100':measure('cwr',0,100), 'compact_1_to_5':measure('compact',1,5),
              'limits':['Selected, previously exposed development cohort; two held cases and a prompt group remain missing.',
                        'Compact overall and CWR score do not measure the six human dimensions identically.',
                        'Source-bound saved scores are not native replay, backend authentication or independent confirmation.'],
              'reader_values_opened':False, 'new_model_calls':False}
    raw = (json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    sys.stdout.buffer.write(raw)

if __name__=='__main__': main()
