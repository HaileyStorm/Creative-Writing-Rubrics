"""Project the retained finite scorer-enumeration results to aggregate counts.

Usage: python completion_sensitivity_v1.py PRIVATE_INPUT_DIR NEW_OUTPUT.json
The inputs contain case identifiers and scores and are not published here.
"""
import hashlib
import json
from pathlib import Path
import sys

PINS = {
    1: ('single-unknown-envelopes-v1.json', 'acb8082c629058b692d8b64edf71436e8aa138adaf63e7abcc81b0d6352b6532'),
    2: ('two-unknown-envelopes-v1.json', 'cc6e3b37309c43247fe44cd5acdc76df0de9f5bd0aecd1133726e85a714ee3d5'),
    3: ('completion-envelopes-3-unknown-v1.json', '113a75fd1b7c0394341e6118e0eb5f266af1d02ca378f06fe97ce2326539a2ff'),
    4: ('completion-envelopes-4-unknown-v1.json', '2c512fb74571e45de68f9a12189296a37ea59f156adc4d7cb986b1de9080d4d1'),
    5: ('completion-envelopes-5-unknown-v1.json', '80b2a0bd452957fdbc4a85cacb4a3149fd3441fe9b9540b8eb272a6a6c92e1d6'),
    6: ('completion-envelopes-6-unknown-v1.json', 'b1cc60a32f716d6539f4bf88a0c612a82fb4d1e1aa7d30f033a21206afb70946'),
    7: ('completion-envelopes-7-unknown-v1.json', '94ae21c08f9f6050f1a32d07bde9fcd7fe4dab77e588a155f674926028542fa3'),
    8: ('completion-envelopes-8-unknown-v1.json', 'e07c0afbf6d25bc7973b094fe5ed015231e0123740a7a54c79224b1e1775aeb1'),
}
INVENTORY = '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'

def summarize(root):
    seen = set()
    groups = []
    for n, (filename, pin) in PINS.items():
        raw = (root / filename).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin:
            raise ValueError('Source aggregate hash mismatch: ' + filename)
        source = json.loads(raw)
        if source['source_inventory_sha256'] != INVENTORY:
            raise ValueError('Inventory binding mismatch')
        rows = source['cases']
        if len(rows) != source['selected_cases']:
            raise ValueError('Selected count mismatch')
        for row in rows:
            if row['case'] in seen or row['required_completions'] != 3 ** n or row['status'] != 'ENUMERATED_FIXED_VERDICT_COMPLETIONS':
                raise ValueError('Duplicate case or incomplete enumeration')
            seen.add(row['case'])
        groups.append({'unassessed_criteria': n, 'cases': len(rows),
                       'enumerated_completions': sum(r['required_completions'] for r in rows),
                       'lower_equal': sum(r['completion_lower'] == r['reported_lower'] for r in rows),
                       'upper_equal': sum(r['completion_upper'] == r['reported_upper'] for r in rows)})
    return {'policy':'psychdepth_fixed_verdict_completion_summary_v1', 'groups':groups,
            'cases':len(seen), 'enumerated_completions':sum(g['enumerated_completions'] for g in groups),
            'lower_equal':sum(g['lower_equal'] for g in groups), 'upper_equal':sum(g['upper_equal'] for g in groups),
            'source_inventory_sha256':INVENTORY,
            'limitations':'Finite scorer substitutions on retained selected development reports, not new judgments, confidence intervals, human validation, provider authentication, or a general guarantee.'}

def main():
    if len(sys.argv)!=3:
        raise SystemExit('Usage: python completion_sensitivity_v1.py PRIVATE_INPUT_DIR NEW_OUTPUT.json')
    result=summarize(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result,out,sort_keys=True,indent=2,allow_nan=False)
        out.write('\n')

if __name__ == '__main__':
    main()
