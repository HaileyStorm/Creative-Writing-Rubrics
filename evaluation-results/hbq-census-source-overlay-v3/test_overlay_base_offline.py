"""Invented metadata only; no research inputs or Git repository writes."""
from copy import deepcopy
import unittest
import overlay_base_offline as o


def fixture():
    commit, head = 'a' * 40, 'b' * 40
    raw = b'invented source; never execute'
    declaration = commit.encode() + b' ' + o.sha(raw).encode()
    objects = {(commit, 'evaluation-results/invented/source.py'): raw,
               (head, 'evaluation-results/invented/README.md'): declaration}
    pin = {'git_path': 'evaluation-results/invented/README.md', 'sha256': o.sha(declaration), 'bytes': len(declaration)}
    source = {'commit': commit, 'path': 'evaluation-results/invented/source.py',
              'sha256': o.sha(raw), 'bytes': len(raw), 'role': 'code'}
    registry = {'policy': 'historical_disposition_coverage_registry_v9',
                'inventory': {'unresolved_declaration_packages': 54},
                'declaration_packages': [{'id': f'p{i}', 'artifact_commitments': [
                    {'locator': pin['git_path'], 'sha256': pin['sha256'], 'bytes': pin['bytes']}]} for i in range(76)],
                'coverage_edges': [{'source_type': 'declaration_package', 'source': f'p{i}',
                                    'relationship': 'unresolved_locator'} for i in range(54)]}
    evidence = {'schema': 'cwr_remaining18_public_source_link_evidence_v1', 'inert': True,
                'prior_inventory_evidence': {'registry_sha256': o.REGISTRY_SHA}, 'declaration_capture_head': head,
                'records': [{'package': f'p{i}', 'classification': 'invented_declared_link',
                             'declaration_metadata_sources': [deepcopy(pin)],
                             'sources': [deepcopy(source)] if i < 17 else []} for i in range(18)]}
    return registry, evidence, objects


class Overlay(unittest.TestCase):
    def test_complete_index_preserves_dispositions_and_declared_relationships(self):
        registry, evidence, objects = fixture()
        before = deepcopy((registry, evidence))
        result = o.build(registry, evidence, lambda c, p: objects.get((c, p)))
        self.assertEqual(len(result['rows']), 54)
        self.assertEqual(sum(r['assessment'] == 'not_assessed_by_this_overlay' for r in result['rows']), 36)
        self.assertTrue(all(r['registry_disposition'] == 'unresolved_locator' for r in result['rows']))
        link = next(r for r in result['rows'] if r['package'] == 'p0')['source_links'][0]
        self.assertEqual(link['byte_check'], 'exact_git_object_bytes_verified_without_execution')
        self.assertTrue(link['literal_commit_in_verified_declaration'])
        self.assertTrue(link['literal_hash_in_verified_declaration'])
        self.assertFalse(link['semantic_relationship_independently_verified'])
        self.assertEqual((registry, evidence), before)

    def test_unavailable_and_frozen_declaration_difference_are_not_promoted(self):
        registry, evidence, objects = fixture()
        registry['declaration_packages'][0]['artifact_commitments'][0]['sha256'] = 'c' * 64
        result = o.build(registry, evidence, lambda c, p: None)
        row = next(r for r in result['rows'] if r['package'] == 'p0')
        self.assertEqual(row['declaration_byte_checks'][0]['registry_commitment_relation'], 'different_from_frozen_registry_bytes')
        self.assertEqual(row['source_links'][0]['byte_check'], 'git_object_unavailable')
        self.assertIsNone(row['source_links'][0]['literal_hash_in_verified_declaration'])
        self.assertFalse(result['registry_disposition_changed'])

    def test_partial_declaration_coverage_is_unknown_unless_hit_observed(self):
        registry, evidence, objects = fixture()
        record = evidence['records'][0]
        missing = deepcopy(record['declaration_metadata_sources'][0])
        missing['git_path'] = 'evaluation-results/invented/missing.md'
        record['declaration_metadata_sources'].append(missing)
        # A hit in the available declaration is positive despite partial coverage.
        result = o.build(registry, evidence, lambda c, p: objects.get((c, p)))
        link = next(r for r in result['rows'] if r['package'] == 'p0')['source_links'][0]
        self.assertTrue(link['literal_hash_in_verified_declaration'])
        # One available nonmatching declaration cannot establish global absence.
        available = b'invented metadata without a source reference'
        pin = record['declaration_metadata_sources'][0]
        pin.update(git_path='evaluation-results/invented/isolated.md',
                   sha256=o.sha(available), bytes=len(available))
        objects[(evidence['declaration_capture_head'], pin['git_path'])] = available
        result = o.build(registry, evidence, lambda c, p: objects.get((c, p)))
        link = next(r for r in result['rows'] if r['package'] == 'p0')['source_links'][0]
        self.assertIsNone(link['literal_hash_in_verified_declaration'])
        self.assertIsNone(link['literal_commit_in_verified_declaration'])
        # With the missing requirement removed, complete observed absence is false.
        record['declaration_metadata_sources'].pop()
        result = o.build(registry, evidence, lambda c, p: objects.get((c, p)))
        link = next(r for r in result['rows'] if r['package'] == 'p0')['source_links'][0]
        self.assertIs(link['literal_hash_in_verified_declaration'], False)
        self.assertIs(link['literal_commit_in_verified_declaration'], False)

    def test_wrong_object_or_foreign_record_rejects(self):
        registry, evidence, objects = fixture()
        with self.assertRaisesRegex(ValueError, 'Git bytes differ'):
            o.build(registry, evidence, lambda c, p: b'changed')
        evidence['records'][0]['package'] = 'p75'
        with self.assertRaisesRegex(ValueError, '18 distinct unresolved'):
            o.build(registry, evidence, lambda c, p: objects.get((c, p)))


if __name__ == '__main__':
    unittest.main()
