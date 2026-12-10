"""Count four saved holistic-threshold verdict patterns without reading targets."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path

HERE = Path(os.environ['CWR_PRIVATE_STUDY']).resolve()
MANIFEST_SHA = '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'
IDS = ['core.holistic_artistic_success.threshold_' + suffix for suffix in
       ('1_functional', '2_effective', '3_keepworthy', '4_exceptional')]


def read(path, expected=None):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected is not None and digest != expected:
        raise ValueError('Saved source differs: ' + path.name)
    return raw, digest


def main():
    manifest, _ = read(HERE / 'verified-predictions/manifest-known-through-061.json', MANIFEST_SHA)
    entries = [x for x in json.loads(manifest)['records'] if x['case'] >= 5]
    if len(entries) != 51 or len({x['case'] for x in entries}) != 51:
        raise ValueError('Prediction inventory differs')
    patterns = Counter()
    for entry in entries:
        n = entry['case']
        record, _ = read(HERE / f'verified-predictions/case-{n:03d}.json', entry['sha256'])
        proof = json.loads(record)['cwr_local_replay']
        root = HERE / f'case-{n:03d}/cwr-run'
        raw, verdict_sha = read(root / 'verdicts.jsonl')
        final, _ = read(root / 'responses/batch-0015.json', proof['checkpoint_sha256'])
        if json.loads(final)['verdicts_sha256'] != verdict_sha:
            raise ValueError('Final verdict binding differs')
        verdicts = [json.loads(line) for line in raw.splitlines() if line.strip()]
        if len(verdicts) != 178 or len({v['question_id'] for v in verdicts}) != 178:
            raise ValueError('Verdict inventory differs')
        by_id = {v['question_id']: v['verdict'] for v in verdicts}
        states = tuple(by_id[qid] for qid in IDS)
        if any(v not in ('YES', 'NO', 'CANNOT_ASSESS', 'NOT_APPLICABLE') for v in states):
            raise ValueError('Unsupported threshold state')
        patterns['/'.join(states)] += 1
    result = {'policy': 'psychdepth_holistic_threshold_patterns_v1', 'cases': len(entries),
              'question_ids_in_order': IDS, 'patterns': dict(sorted(patterns.items())),
              'manifest_sha256': MANIFEST_SHA,
              'limitations': 'Selected previously completed development cases with shared sources and readers. These are saved model verdict patterns, not evidence of literary correctness, original provider authenticity, independent trials, human agreement or general performance. No input or original result was changed.'}
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with (Path.cwd() / 'holistic-threshold-patterns-v1.json').open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({'sha256': hashlib.sha256(raw).hexdigest(), 'patterns': dict(patterns)}))


if __name__ == '__main__':
    main()
