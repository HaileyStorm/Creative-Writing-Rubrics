"""Compare the two frozen public Git-tree inventories without reading results."""
import hashlib
import json
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit('usage: compare.py <previous-manifest.jsonl>')
here = Path(__file__).resolve().parent
def records(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Manifest bytes differ')
    rows = [json.loads(line) for line in raw.splitlines()]
    by_path = {row['path']: row for row in rows}
    if len(rows) != len(by_path):
        raise ValueError('Duplicate path')
    return by_path

old = records(Path(sys.argv[1]), '24127b327346cd8e8cf97f5a65fe383aa63f6c3c945ca46b007063e44e0608bf')
new = records(here / 'manifest.jsonl', '0fca5455754df9a52bb3d64222cf8e7f1cec5067f8c34f53a9de5edbc39ac333')
shared = old.keys() & new.keys()
result = {
    'policy': 'public_git_tree_census_delta_v1',
    'old_manifest_sha256': '24127b327346cd8e8cf97f5a65fe383aa63f6c3c945ca46b007063e44e0608bf',
    'new_manifest_sha256': '0fca5455754df9a52bb3d64222cf8e7f1cec5067f8c34f53a9de5edbc39ac333',
    'added_paths': len(new.keys() - old.keys()),
    'removed_paths': len(old.keys() - new.keys()),
    'same_path_changed_blob': sum(old[k]['git_blob_sha1'] != new[k]['git_blob_sha1'] for k in shared),
    'same_path_same_blob': sum(old[k]['git_blob_sha1'] == new[k]['git_blob_sha1'] for k in shared),
    'new_result_directories': len({v['result_directory'] for v in new.values()} - {v['result_directory'] for v in old.values()}),
    'limitations': ['Path-level Git-tree comparison only; renames count as removal and addition.',
                    'Artifact paths and shared blobs are not independent observations or proof of provider contact.',
                    'Untracked, private, external and later files and request/leaf dispositions are not included.'],
}
sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2) + '\n').encode('utf-8'))
