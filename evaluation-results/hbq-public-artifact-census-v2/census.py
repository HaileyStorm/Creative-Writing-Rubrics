"""Regenerate a newer public Git-tree census using the frozen v1 parser."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

COMMIT = '36ef76f7d5b2e5af9559009208bf2e618baedd30'
V1_PATH = 'evaluation-results/hbq-public-artifact-census-v1/census.py'
V1_SHA256 = 'a0cc228241034cb36028def11be52cdb8a30804acd71481047dd4d9d19dc2d49'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args()
    if args.verify == bool(args.output_dir):
        parser.error('choose exactly one of --verify or --output-dir')
    raw = subprocess.run(['git', '-C', str(args.repo), 'show', COMMIT + ':' + V1_PATH],
                         check=True, stdout=subprocess.PIPE).stdout
    if hashlib.sha256(raw).hexdigest() != V1_SHA256:
        raise ValueError('Frozen v1 census source differs')
    namespace = {'__name__': 'frozen_census', '__file__': V1_PATH}
    exec(compile(raw, V1_PATH, 'exec'), namespace)
    namespace['COMMIT'] = COMMIT
    manifest, old_summary = namespace['generate'](args.repo)
    summary = json.loads(old_summary)
    summary['schema'] = 'tracked-public-evaluation-artifact-census-v2'
    report = (json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    directory = Path(__file__).resolve().parent if args.verify else args.output_dir
    for name, data in (('manifest.jsonl', manifest), ('summary.json', report)):
        path = directory / name
        if args.verify:
            if path.read_bytes() != data:
                raise ValueError(name + ' differs')
        else:
            with path.open('xb') as out:
                out.write(data)
    print('Verified' if args.verify else 'Created', 'pinned public artifact census')

if __name__ == '__main__':
    main()
