"""Project a small cross-study evidence register from published aggregates."""
import hashlib
import json
from pathlib import Path
import sys

PINS = {
    'dryad_match': ('hbq-dryad-matched-methods-development-v1/summary.json', '5dbd78e1736f4c9e6871c8171a1333bcc52a87fc016187b275640679b1ae7157'),
    'dryad_ladder': ('hbq-dryad-matched-methods-development-v1/ladder-summary.json', 'd8e43c04081a0a3194cd3f06ec673e244f315abc22bcdf3517f25c024d68769c'),
    'hf32_length': ('hbq-hf32-length-baseline-v1/aggregate.json', 'b935351796ba8575474fdaaf85df39a2795ed23025809ac0fd93f3b746146808'),
    'ttcw_ladder': ('hbq-sol-ttcw-ladder-development-20261027/analysis.json', '808ef53ca2512fc53df0bc24794fac96b272fcb6a529e779f68bd4235284fac7'),
    'repeatability': ('hbq-multisample-repeatability-v1-completed-result-v1/result.json', '54ce84aa498b9d6867d9db54d8d8854d0735a2ad1171f634fffd62bb0d8d2ab6'),
}


def load(root, entry):
    path, expected = entry
    raw = (root / 'evaluation-results' / path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('source changed: ' + path)
    return json.loads(raw)


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: project.py CWR_REPOSITORY')
    root = Path(sys.argv[1])
    data = {name: load(root, entry) for name, entry in PINS.items()}
    match, ladder = data['dryad_match'], data['dryad_ladder']
    hf, ttcw, repeat = data['hf32_length'], data['ttcw_ladder'], data['repeatability']
    output = {
        'policy': 'published_development_evidence_register_v1',
        'source_sha256': {key: value[1] for key, value in PINS.items()},
        'dryad': {
            'three_method_stories': match['three_way_stories'],
            'four_method_stories': match['four_way_stories'],
            'three_method_correlations': {axis: {name: record['spearman'] for name, record in methods.items()}
                                          for axis, methods in match['three_way'].items()},
            'leave_one_out_grok_minus_sol': {axis: row['grok_minus_sol_rho']
                                             for axis, row in match['leave_one_out'].items()},
            'ladder_stories': ladder['dev_stories'],
            'ladder_stories_with_changes': ladder['stories_with_changes'],
            'limitations': 'Retrospective selected cohorts; reconstructed and separately collected scores; not a winner or human ceiling.',
        },
        'hf32': {
            'planned_works': hf['planned_works'],
            'complete_hbq_banks': hf['complete_hbq_banks'],
            'axes': {axis: {key: row[key] for key in (
                'matched_works', 'spearman_length_reference', 'spearman_hbq_reference',
                'spearman_ttcw_reference')} for axis, row in hf['matched_results'].items()},
            'limitations': 'Expert and reader axes are different constructs and their same-axis 19-work cohorts need not coincide.',
        },
        'ttcw': {
            'planned_works': ttcw['planned_works'],
            'complete_banks': ttcw['original_complete_banks'],
            'banks_with_projection_changes': ttcw['banks_with_projection_changes'],
            'complete_cohort_candidate_rho': ttcw['tables']['HBQ_numeric_29']['candidate_expert_rho'],
            'complete_cohort_text_control_rho': ttcw['tables']['HBQ_numeric_29']['cached_TTR_expert_rho'],
            'limitations': 'Previously exposed 29-bank subset; original 33-shared-work rule unmet; expert fraction is not 42 independent people.',
        },
        'repeatability': {
            'geometry': repeat['geometry'],
            'hbq_five_repeat_leaf_agreement': repeat['hbq_leaf_repeatability_aggregate']['exact_all_repetition_agreement'],
            'hbq_pooled_alignment_rho': next(x['pooled_descriptive_rho'] for x in repeat['descriptive_alignment']['arms'] if x['arm'] == 'hbq_short_story_batch32'),
            'hbq_alignment_cohorts': repeat['descriptive_alignment']['hbq_version_cohorts'],
            'limitations': 'Pooled association mixes item and rubric-version cohorts; stable model outputs do not establish human validity.',
        },
        'global_limitations': [
            'These are distinct retrospective development summaries with differing populations, methods and denominators; do not pool them or count them as new observations.',
            'No result establishes causal benefit, independent confirmation, superiority, native provider attestation or candidate promotion.',
            'This register is a selected evidence guide, not a complete research census or a final release assessment.',
        ],
    }
    print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
