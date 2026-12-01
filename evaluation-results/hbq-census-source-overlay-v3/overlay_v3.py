"""V3: no-lazy-fetch source-link overlay; retained relationships unchanged."""
from __future__ import annotations
import argparse
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import overlay_base_offline as v1

PRIOR = {
    1: ('census-unified-private-v1-20261115.json', 'e7602266b3e92cdb39cd025941aae3879fff2d50018eea6676ce9ec8efb05211'),
    3: ('census-unified-private-v3-20261115.json', '05c195f95c58260e7a461a76a4a61964e872186e6880be483991dd8d3deadb4c'),
    5: ('census-unified-private-v5-20261115.json', 'be626002968071ebf5eab57ce7777a7b540cbdff31913274ce27c8691bc9634f'),
    7: ('census-unified-private-v7-20261115.json', '725302cda19e45c4c3df82b89177f32692b7b5388c486986be9ce1762e01770c'),
    8: ('census-unified-private-v8-20261115.json', '850d9233c9346cfebcebcf234dc677b642ad4a7f48805e9dac5b691bfcbe2b77'),
    9: ('census-unified-private-v9-20261116.json', 'e3320e40c9adfb52931c303b01a765580fbeb3fd3a1ae1540be76bd1f5d4515c'),
    10: ('census-unified-private-v10-20261116.json', '007c43e99536092e4ecf7ac0e5fa28c60df2dfd198f270531a367c37e5e38892'),
    11: ('census-unified-private-v11-20261116.json', '3ce425a77e9355ff03c016771f29625ae815b714d3617b3e79073bbcabb3a282'),
}
V1_SHA = '870c51f18ae54a6898f444567c7bb9894b384acc24e4b9228b68189d50d7f3ad'
V5_SHA = 'bf7275ef2064e99c0fd0a508a0e37f2677a52915f72f7a3116e57d7015ffaff5'
V6_SHA = '12350958004eb9e0d3c48b92d5a728255bf5744bbefb6a9e9eff1b4e0cb01ff2'
V5_PACKAGE = 'hbq-human-alignment-optimizer-v5-f20-broader-development-sol-result-v1'
V6_PACKAGE = 'hbq-human-alignment-optimizer-v6-desc15-referent-sol-veto-result-v1'
V6_COMMIT = 'cf9c58665eb33bb3b83264d1e9272c7e030cb18b'
V6_EXECUTOR = 'f900e2bda4922b44ba5f9a027a889cae56e1b808670c3ef05d441ac664192c92'


def git_read(repository, commit, path):
    v1.require(isinstance(commit, str) and re.fullmatch('[0-9a-f]{40}', commit), 'Exact Git commit required')
    v1.require(isinstance(path, str) and path.startswith(('evaluation-results/', 'tests/')) and
               '..' not in PurePosixPath(path).parts and '\\' not in path, 'Public code/metadata path required')
    env = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0',
               GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1')
    result = subprocess.run(['git', '--no-lazy-fetch', '--no-replace-objects',
                             '--no-pager', '--no-optional-locks', '-c', 'core.fsmonitor=false',
                             '-C', str(repository), 'show', '--no-ext-diff', '--no-textconv', f'{commit}:{path}'],
                            capture_output=True, timeout=30, env=env,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if result.returncode:
        return None
    v1.require(len(result.stdout) <= v1.LIMIT, 'Git object exceeds bound')
    return result.stdout


def prior_links(prior):
    """Project only retained report relationships; never follow their pointers."""
    v1.require(set(prior) == set(PRIOR), 'Exact eight prior reports required')
    rows = {}
    def add(version, pointer, package, record, historically_reported=False):
        evidence = {'report_version': version, 'report_sha256': PRIOR[version][1], 'json_pointer': pointer,
                    'retained_record_sha256': v1.sha(v1.encode(record)),
                    'qualification': ('historically_reported_byte_matches_not_rechecked' if historically_reported
                                      else 'retained_source_lead_membership_only'),
                    'referenced_artifacts_opened': False}
        rows.setdefault(package, []).append(evidence)
    for i, record in enumerate(prior[1]['historical_source_links']):
        add(1, f'/historical_source_links/{i}', record['package'], record, True)
    for version, field in ((3, 'new_source_link'), (5, 'figurative_source_link')):
        record = prior[version][field]
        add(version, '/' + field, record['package'], record, True)
    for i, record in enumerate(prior[7]['new_hanna_v10_source_links']):
        add(7, f'/new_hanna_v10_source_links/{i}', record['package'], record, True)
    for version, field in ((8, 'new_v12_source_lead_packages'), (9, 'new_v11_source_link_packages')):
        for i, package in enumerate(prior[version][field]):
            add(version, f'/{field}/{i}', package, package)
    package = prior[10]['new_desc18_source_link_package']
    add(10, '/new_desc18_source_link_package', package, package)
    v1.require(len(rows) == 34 and prior[11]['packages_with_source_link_leads'] == 34,
               'Prior34 union or terminal count differs')
    return rows


def build(registry, evidence, prior, receipt, declaration, reader):
    result = v1.build(registry, evidence, reader)
    previous = prior_links(prior)
    assessed = {r['package'] for r in evidence['records']}
    all_ids = {r['package'] for r in result['rows']}
    v1.require(receipt['schema'] == 'cwr-hanna-v5-sol-source-link-v1' and
               receipt['package'] == V5_PACKAGE and receipt['registry_sha256'] == v1.REGISTRY_SHA and
               receipt['prior_census_sha256'] == PRIOR[11][1] and
               receipt['prior_partial_source_leads'] == 34 and receipt['partial_source_leads_including_this'] == 35,
               'V5 receipt lineage differs')
    v1.require(declaration['format_version'] == 1 and declaration['study_id'] == V6_PACKAGE and
               declaration['kind'] == 'provider_free_desc15_referent_cross_model_sol_veto_replay' and
               declaration['pins']['executor_commit'] == V6_COMMIT and
               declaration['pins']['executor_sha256'] == V6_EXECUTOR, 'V6 declaration differs')
    supplemental = set(previous) | {V5_PACKAGE, V6_PACKAGE}
    v1.require(len(supplemental) == 36 and not supplemental & assessed and supplemental | assessed == all_ids,
               '34+1+1 and18 must be disjoint and cover exact54')
    for row in result['rows']:
        package = row['package']
        if package in previous:
            row.update(assessment='retained_lead_metadata_assessed', retained_source_leads=previous[package])
        elif package == V5_PACKAGE:
            checks = []
            for path, digest in sorted(receipt['verified_public_source_sha256'].items()):
                v1.require(isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest), 'Invalid V5 source digest')
                raw = reader(receipt['source_commit'], path)
                if raw is not None:
                    v1.require(v1.sha(raw) == digest, 'V5 public Git bytes differ')
                checks.append({'commit': receipt['source_commit'], 'path': path, 'sha256': digest,
                               'bytes': len(raw) if raw is not None else None,
                               'byte_check': 'independently_rechecked_git_bytes' if raw is not None else 'git_object_unavailable'})
            v1.require(len(checks) == 4, 'Four V5 receipt source commitments required')
            row.update(assessment='historical_public_byte_check_receipt_and_current_checks',
                       historical_receipt_sha256=V5_SHA,
                       historical_reported_byte_checks=receipt['verified_public_source_sha256'],
                       independently_rechecked_public_objects=checks,
                       semantic_relationship_independently_verified=False)
        elif package == V6_PACKAGE:
            row.update(assessment='public_declaration_only', declaration_sha256=V6_SHA,
                       declared_executor_commit=V6_COMMIT, declared_executor_sha256=V6_EXECUTOR,
                       executor_byte_check='not_assessed_no_executor_path_bound_by_declaration',
                       semantic_relationship_independently_verified=False)
    result.update(schema='cwr_census_source_link_overlay_v3', not_assessed_by_this_overlay=0,
                  retained_prior_lead_declarations=34, historical_public_byte_check_receipts=1,
                  separate_public_declarations=1, v1_assessments_preserved=18)
    result['limits'] = [x for x in result['limits'] if not x.startswith('Reported prior35')]
    result['limits'].extend(['Retained prior source-lead reports are pinned metadata, not newly checked referenced bytes.',
                             'Historical byte checks, current Git checks and declarations are distinct; all54 dispositions remain unresolved.',
                             'V6 executor hash is declared; no executor path or independent byte-check receipt is supplied.'])
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('registry', 'evidence', 'prior-root', 'v5-receipt', 'v6-declaration', 'repository', 'output'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    dependency = Path(v1.__file__).read_bytes()
    v1.require(v1.sha(dependency) == V1_SHA, 'Captured offline base source differs')
    source = Path(__file__).read_bytes()
    captured = {}
    def read(path, digest):
        raw = path.read_bytes()
        v1.require(len(raw) <= v1.LIMIT and v1.sha(raw) == digest, 'Pinned metadata differs')
        captured[path] = raw
        return v1.parse(raw)
    registry = read(args.registry, v1.REGISTRY_SHA)
    evidence = read(args.evidence, v1.EVIDENCE_SHA)
    prior = {n: read(args.prior_root / name, digest) for n, (name, digest) in PRIOR.items()}
    receipt, declaration = read(args.v5_receipt, V5_SHA), read(args.v6_declaration, V6_SHA)
    v1.require(not args.output.exists(), 'Fresh output directory required')
    result = build(registry, evidence, prior, receipt, declaration,
                   lambda commit, path: git_read(args.repository, commit, path))
    v1.require(all(path.read_bytes() == raw for path, raw in captured.items()) and
               Path(__file__).read_bytes() == source and Path(v1.__file__).read_bytes() == dependency,
               'Metadata/source file drift')
    result.update(overlay_source_sha256=v1.sha(source), captured_offline_base_source_sha256=V1_SHA,
                  git_read_policy='no_lazy_fetch_no_replacements_no_external_diff_no_textconv_v1',
                  input_metadata_sha256={path.name: v1.sha(raw) for path, raw in captured.items()},
                  source_file_hashes_not_loaded_code_authentication=True)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / 'overlay.json').open('xb') as handle:
        handle.write(v1.encode(result)); handle.flush(); os.fsync(handle.fileno())
    print('V3 offline overlay written;54 original unresolved dispositions preserved')


if __name__ == '__main__':
    main()
