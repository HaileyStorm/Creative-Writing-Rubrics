"""Extend the selected public evidence index with four completed studies."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

DEFAULT_ROOT = Path(__file__).resolve().parent.parent


def source(root, path, policy):
    raw = (root / path).read_bytes()
    value = json.loads(raw)
    if value.get('policy') != policy:
        raise ValueError('Unexpected policy: ' + path)
    return value, {'path': path, 'sha256': hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, default=DEFAULT_ROOT)
    root = parser.parse_args().evaluation_root.resolve()
    script = root / 'hbq-cross-dataset-evidence-matrix-v1/build_public_index_v4.py'
    prior = json.loads(subprocess.run([sys.executable, str(script), '--evaluation-root', str(root)],
                                       check=True, capture_output=True, text=True, encoding='utf-8').stdout)
    if prior.get('schema') != 'cwr_selected_public_evidence_index_v4':
        raise ValueError('Unexpected prior index')
    wpb, wpb_ref = source(root, 'hbq-wpb-seven-pair-development-v1/aggregate.json', 'wpb_seven_reference_comparison_v1')
    strict, strict_ref = source(root, 'hbq-wpb-seven-pair-development-v1/strict-comparability-v1.json', 'wpb_strict_report_comparability_sensitivity_v1')
    narra, narra_ref = source(root, 'hbq-narradetect-novel-pilot-v1/aggregate.json', 'narradetect_novel_matched_pair_coder_v1')
    sigma, sigma_ref = source(root, 'hbq-sigma-human-passages-v1/aggregate.json', 'sigma_passage_public_summary_v1')
    linkage, linkage_ref = source(root, 'hbq-sigma-human-passages-v1/reviewer-linkage-sensitivity-v1.json', 'sigma_reviewer_linkage_sensitivity_v1')
    human, human_ref = source(root, 'hbq-sigma-human-passages-v1/interreviewer-agreement-v1.json', 'sigma_within_passage_reviewer_agreement_v1')
    pair, pair_ref = source(root, 'hbq-revision-feedback-cross-form-v1/pairwise-aggregate.json', 'cross_form_revision_pairwise_analysis_v2')
    targeted, targeted_ref = source(root, 'hbq-revision-feedback-cross-form-v1/targeted-aggregate.json', 'revision_targeted_criterion_summary_v1')
    if (strict['original_analysis_sha256'] != wpb_ref['sha256']
            or linkage['freeze_sha256'] != sigma['prediction_freeze_sha256']
            or human['freeze_sha256'] != sigma['prediction_freeze_sha256']):
        raise ValueError('Supplement and study bindings differ')
    dims = {}
    for name, dimension in narra['dimensions'].items():
        dims[name] = {'planned_pair_coder_slots': dimension['planned_pair_coder_slots'],
                      'pooled': dimension['pooled'], 'cwr_states': dimension['cwr_states'],
                      'direct_states': dimension['direct_states']}
    output = {
        'schema': 'cwr_selected_public_evidence_index_v5',
        'base_index_v4': prior,
        'recent_completed_studies': {
            'wpb': {'planned_pairs': wpb['planned_pairs'], 'methods': wpb['methods'],
                    'candidate_vs_baseline': wpb['candidate_vs_baseline'],
                    'strict_report_sensitivity': strict['baseline'],
                    'sources': [wpb_ref, strict_ref], 'limitations': wpb['limitations'] + strict['limitations']},
            'narradetect': {'selected_passages': narra['cases'], 'dimensions': dims,
                            'sources': [narra_ref], 'limitations': narra['limitations']},
            'sigma': {'planned_passages': sigma['planned_cases'], 'completed_passages': sigma['completed_cases'],
                      'matched_dimensions': sigma['matched_dimensions'],
                      'reviewer_linkage_sensitivity': linkage['dimensions'],
                      'within_passage_reviewer_agreement': human['dimensions'],
                      'sources': [sigma_ref, linkage_ref, human_ref],
                      'limitations': [sigma['limitations'], linkage['limitations'], human['limitations']]},
            'revision_utility': {'planned_roots': pair['planned_roots'], 'planned_pairwise_requests': pair['planned_requests'],
                                 'completed_pairwise_requests': pair['completed_requests'], 'pairwise_dispositions': pair['counts'],
                                 'targeted_planned': targeted['assessment_requests_planned'],
                                 'targeted_completed': targeted['assessment_requests_completed'],
                                 'paired_targeted_states': targeted['paired_states'],
                                 'sources': [pair_ref, targeted_ref], 'limitations': [pair['limits'], targeted['limitations']]},
        },
        'scope': 'Selected public aggregate views; these studies have different populations, measures and units. No pooled leaderboard, provider authentication, independent confirmation, complete project census or candidate promotion follows.',
    }
    sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2, allow_nan=False)+'\n').encode('utf-8'))


if __name__ == '__main__':
    main()
