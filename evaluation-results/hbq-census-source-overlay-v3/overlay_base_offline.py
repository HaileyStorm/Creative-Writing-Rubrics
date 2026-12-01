"""Offline transport revision of source-link overlay; dispositions never change."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

REGISTRY_SHA = '32ad80fd4253694a34cfefe8236365c795c1f58d9ccdce530453347fd723d37e'
EVIDENCE_SHA = '4ced71f90916c203d08009a8c3397de6278322d1df99bca7e69a2eb48438b56a'
LIMIT = 16 * 1024 * 1024


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(',', ':')) + '\n').encode('utf-8')


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'Duplicate metadata key')
            result[key] = value
        return result
    def finite(value):
        number = float(value)
        require(math.isfinite(number), 'Nonfinite metadata')
        return number
    return json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_float=finite,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Nonfinite metadata')))


def git_read(repo, commit, path):
    require(isinstance(commit, str) and re.fullmatch('[0-9a-f]{40}', commit), 'Exact Git commit required')
    require(isinstance(path, str) and path.startswith('evaluation-results/') and
            '..' not in PurePosixPath(path).parts and '\\' not in path, 'Public repository path required')
    env = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0',
               GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1')
    result = subprocess.run(['git', '--no-lazy-fetch', '--no-replace-objects',
                             '--no-pager', '--no-optional-locks', '-c', 'core.fsmonitor=false',
                             '-C', str(repo), 'show', '--no-ext-diff', '--no-textconv', f'{commit}:{path}'],
                            capture_output=True, timeout=30, env=env,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if result.returncode:
        return None  # Unavailable objects remain unverified; never fetch/reconstruct.
    require(len(result.stdout) <= LIMIT, 'Public Git object exceeds bound')
    return result.stdout


def verify_object(pin, commit, reader):
    path = pin.get('git_path', pin.get('path'))
    require(type(pin.get('bytes')) is int and 0 <= pin['bytes'] <= LIMIT and
            isinstance(pin.get('sha256'), str) and re.fullmatch('[0-9a-f]{64}', pin['sha256']),
            'Exact public byte commitment required')
    raw = reader(commit, path)
    result = {'commit': commit, 'path': path, 'sha256': pin['sha256'], 'bytes': pin['bytes']}
    if raw is None:
        return {**result, 'byte_check': 'git_object_unavailable'}, None
    require(len(raw) == pin['bytes'] and sha(raw) == pin['sha256'], 'Public Git bytes differ from evidence')
    return {**result, 'byte_check': 'exact_git_object_bytes_verified_without_execution'}, raw


def build(registry, evidence, reader):
    require(registry['policy'] == 'historical_disposition_coverage_registry_v9' and
            registry['inventory']['unresolved_declaration_packages'] == 54, 'Exact V9 registry contract required')
    packages = {p['id']: p for p in registry['declaration_packages']}
    require(len(packages) == len(registry['declaration_packages']) == 76, 'Declaration IDs/count differ')
    unresolved = {e['source'] for e in registry['coverage_edges']
                  if e['source_type'] == 'declaration_package' and e['relationship'] == 'unresolved_locator'}
    require(len(unresolved) == 54 and unresolved <= packages.keys(), '54 known unresolved IDs required')
    require(evidence['schema'] == 'cwr_remaining18_public_source_link_evidence_v1' and evidence['inert'] is True,
            'Exact inert source evidence required')
    require(evidence['prior_inventory_evidence']['registry_sha256'] == REGISTRY_SHA,
            'Evidence points to another registry')
    records = {r['package']: r for r in evidence['records']}
    require(len(records) == len(evidence['records']) == 18 and records.keys() <= unresolved,
            '18 distinct unresolved evidence records required')
    head = evidence['declaration_capture_head']
    rows = []
    for pid in sorted(unresolved):
        row = {'package': pid, 'registry_disposition': 'unresolved_locator',
               'registry_declaration_sha256': sha(encode(packages[pid])),
               'assessment': 'not_assessed_by_this_overlay', 'declaration_byte_checks': [], 'source_links': []}
        if pid in records:
            record = records[pid]
            row.update(assessment='packet_assessed', packet_classification=record['classification'])
            commitments = {p['locator']: p for p in packages[pid]['artifact_commitments']}
            declarations = []
            for pin in record['declaration_metadata_sources']:
                checked, raw = verify_object(pin, head, reader)
                frozen = commitments.get(pin['git_path'])
                checked['registry_commitment_relation'] = (
                    'not_recorded_in_frozen_registry' if frozen is None else
                    'matches_frozen_registry_bytes' if (frozen['sha256'], frozen['bytes']) ==
                    (pin['sha256'], pin['bytes']) else 'different_from_frozen_registry_bytes')
                row['declaration_byte_checks'].append(checked)
                if raw is not None:
                    declarations.append(raw)
            for source in record['sources']:
                checked, _ = verify_object(source, source['commit'], reader)
                def literal_observed(value):
                    if any(value.encode() in raw for raw in declarations):
                        return True
                    return False if record['declaration_metadata_sources'] and len(declarations) == len(record['declaration_metadata_sources']) else None
                checked.update(role=source['role'], relationship='declared_by_reviewed_evidence_packet',
                               semantic_relationship_independently_verified=False,
                               literal_commit_in_verified_declaration=literal_observed(source['commit']),
                               literal_hash_in_verified_declaration=literal_observed(source['sha256']))
                row['source_links'].append(checked)
        rows.append(row)
    return {'schema': 'cwr_census_source_link_overlay_v1', 'registry_sha256': REGISTRY_SHA,
            'evidence_sha256': EVIDENCE_SHA, 'registry_disposition_changed': False,
            'indexed_unresolved_declarations': 54, 'packet_assessed_declarations': 18,
            'not_assessed_by_this_overlay': 36, 'rows': rows,
            'new_votes': 0, 'provider_contacts_made': 0, 'historical_execution_replayed': False,
            'physical_contact_cardinality': None,
            'limits': ['Git byte equality verifies supplied public objects, not an execution or native receipt.',
                       'Source relationships remain declarations in the pinned evidence packet; literal matches are lexical only.',
                       'Reported prior35 and separate one-package review are not independently reassessed here.',
                       'Unavailable Git objects remain explicitly unverified; no fetch or worktree substitution occurs.',
                       'No vote/contact totals, source authenticity, global completeness, capacity or admission follow.',
                       'All54 original unresolved dispositions remain unchanged; overlapping links are not independent observations.']}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('registry', 'evidence', 'repository', 'output'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    source = Path(__file__).read_bytes()
    raw_registry, raw_evidence = args.registry.read_bytes(), args.evidence.read_bytes()
    require(len(raw_registry) <= LIMIT and sha(raw_registry) == REGISTRY_SHA, 'Registry pin differs')
    require(len(raw_evidence) <= LIMIT and sha(raw_evidence) == EVIDENCE_SHA, 'Evidence pin differs')
    require(not args.output.exists(), 'Fresh output directory required')
    result = build(parse(raw_registry), parse(raw_evidence),
                   lambda commit, path: git_read(args.repository, commit, path))
    require(args.registry.read_bytes() == raw_registry and args.evidence.read_bytes() == raw_evidence and
            Path(__file__).read_bytes() == source, 'Input/source file drift')
    result['overlay_source_sha256'] = sha(source)
    result['source_file_hash_not_loaded_code_authentication'] = True
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / 'overlay.json').open('xb') as handle:
        handle.write(encode(result)); handle.flush(); os.fsync(handle.fileno())
    print(json.dumps({'state': 'overlay_written', 'indexed': 54, 'registry_disposition_changed': False}))


if __name__ == '__main__':
    main()
