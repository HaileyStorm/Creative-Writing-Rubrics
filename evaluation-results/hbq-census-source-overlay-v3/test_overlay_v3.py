"""Invented V2 join checks over a stand-in for the separately tested V1 output."""
from copy import deepcopy
import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import overlay_v3 as o


def fixture():
    ids = [f'p{i}' for i in range(52)] + [o.V5_PACKAGE, o.V6_PACKAGE]
    base = {'schema': 'cwr_census_source_link_overlay_v1', 'not_assessed_by_this_overlay': 36,
            'registry_disposition_changed': False, 'limits': [],
            'rows': [{'package': p, 'registry_disposition': 'unresolved_locator',
                      'assessment': 'packet_assessed' if i < 18 else 'not_assessed_by_this_overlay',
                      'source_links': [{'relationship': 'invented_declared', 'byte_check': 'unavailable'}] if i < 18 else []}
                     for i, p in enumerate(ids)]}
    prior = {n: {} for n in o.PRIOR}
    prior[1]['historical_source_links'] = [{'package': f'p{i}', 'matches': [{'sha256': 'a'*64}]}
                                          for i in range(18, 43)]
    prior[3]['new_source_link'] = {'package': 'p43'}
    prior[5]['figurative_source_link'] = {'package': 'p44'}
    prior[7]['new_hanna_v10_source_links'] = [{'package': 'p45'}, {'package': 'p46'}]
    prior[8]['new_v12_source_lead_packages'] = ['p47', 'p48']
    prior[9]['new_v11_source_link_packages'] = ['p49', 'p50']
    prior[10]['new_desc18_source_link_package'] = 'p51'
    prior[11]['packages_with_source_link_leads'] = 34
    raw = b'invented public bytes; not executable'
    receipt = {'schema': 'cwr-hanna-v5-sol-source-link-v1', 'package': o.V5_PACKAGE,
               'registry_sha256': o.v1.REGISTRY_SHA, 'prior_census_sha256': o.PRIOR[11][1],
               'prior_partial_source_leads': 34, 'partial_source_leads_including_this': 35,
               'source_commit': 'b'*40, 'verified_public_source_sha256': {
                   f'evaluation-results/invented/source{i}.py': o.v1.sha(raw) for i in range(4)}}
    declaration = {'format_version': 1, 'study_id': o.V6_PACKAGE,
                   'kind': 'provider_free_desc15_referent_cross_model_sol_veto_replay',
                   'pins': {'executor_commit': o.V6_COMMIT, 'executor_sha256': o.V6_EXECUTOR}}
    evidence = {'records': [{'package': p} for p in ids[:18]]}
    return base, prior, receipt, declaration, evidence, raw


class OverlayV2(unittest.TestCase):
    def test_both_git_helpers_override_lazy_fetch_and_do_not_retry_missing_objects(self):
        for helper, path in ((o.v1.git_read, 'evaluation-results/invented/source.py'),
                             (o.git_read, 'tests/invented.py')):
            calls = []
            def fake_git(argv, **kwargs):
                calls.append(argv)
                self.assertEqual(kwargs['env']['GIT_NO_LAZY_FETCH'], '1')
                self.assertEqual(kwargs['env']['GIT_TERMINAL_PROMPT'], '0')
                self.assertEqual(kwargs['env']['GIT_OPTIONAL_LOCKS'], '0')
                self.assertIn('--no-lazy-fetch', argv)
                self.assertIn('--no-replace-objects', argv)
                self.assertIn('--no-pager', argv)
                self.assertIn('--no-optional-locks', argv)
                self.assertIn('core.fsmonitor=false', argv)
                self.assertIn('--no-ext-diff', argv)
                self.assertIn('--no-textconv', argv)
                self.assertEqual(argv[-1], 'a' * 40 + ':' + path)
                return SimpleNamespace(returncode=128, stdout=b'', stderr=b'missing promisor object')
            with self.subTest(helper=helper.__module__), patch.dict(os.environ, {'GIT_NO_LAZY_FETCH': '0'}):
                with patch.object(o.subprocess, 'run', side_effect=fake_git):
                    self.assertIsNone(helper('invented-repository', 'a' * 40, path))
                self.assertEqual(len(calls), 1)
                self.assertEqual(os.environ['GIT_NO_LAZY_FETCH'], '0')
                with patch.object(o.subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout=b'raw object')):
                    self.assertEqual(helper('invented-repository', 'a' * 40, path), b'raw object')

    def test_exact54_join_preserves18_and_separates_evidence_strength(self):
        base, prior, receipt, declaration, evidence, raw = fixture()
        original = deepcopy((base, prior, receipt, declaration, evidence))
        with patch.object(o.v1, 'build', return_value=deepcopy(base)):
            result = o.build({}, evidence, prior, receipt, declaration, lambda c, p: raw)
        self.assertEqual(result['rows'][:18], base['rows'][:18])
        self.assertEqual(len(result['rows']), 54)
        self.assertTrue(all(r['registry_disposition'] == 'unresolved_locator' for r in result['rows']))
        rows = {r['package']: r for r in result['rows']}
        self.assertEqual(rows['p18']['retained_source_leads'][0]['qualification'], 'historically_reported_byte_matches_not_rechecked')
        self.assertEqual(rows['p47']['retained_source_leads'][0]['qualification'], 'retained_source_lead_membership_only')
        self.assertEqual(len(rows[o.V5_PACKAGE]['independently_rechecked_public_objects']), 4)
        self.assertEqual(rows[o.V6_PACKAGE]['assessment'], 'public_declaration_only')
        self.assertEqual((base, prior, receipt, declaration, evidence), original)

    def test_missing_git_bytes_are_unverified_and_wrong_bytes_reject(self):
        base, prior, receipt, declaration, evidence, raw = fixture()
        with patch.object(o.v1, 'build', return_value=deepcopy(base)):
            result = o.build({}, evidence, prior, receipt, declaration, lambda c, p: None)
        row = next(r for r in result['rows'] if r['package'] == o.V5_PACKAGE)
        self.assertTrue(all(x['byte_check'] == 'git_object_unavailable' and x['bytes'] is None
                            for x in row['independently_rechecked_public_objects']))
        with patch.object(o.v1, 'build', return_value=deepcopy(base)), self.assertRaisesRegex(ValueError, 'Git bytes differ'):
            o.build({}, evidence, prior, receipt, declaration, lambda c, p: b'wrong bytes')

    def test_overlapping_or_changed_prior_union_rejects(self):
        base, prior, receipt, declaration, evidence, raw = fixture()
        prior[8]['new_v12_source_lead_packages'][0] = 'p0'
        with patch.object(o.v1, 'build', return_value=deepcopy(base)), self.assertRaisesRegex(ValueError, 'disjoint'):
            o.build({}, evidence, prior, receipt, declaration, lambda c, p: raw)
        prior[8]['new_v12_source_lead_packages'][0] = 'p48'
        with self.assertRaisesRegex(ValueError, 'Prior34'):
            o.prior_links(prior)


if __name__ == '__main__':
    unittest.main()
