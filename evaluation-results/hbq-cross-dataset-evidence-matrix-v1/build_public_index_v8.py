"""Extend the selected public index with poetry imagery and sentence ablation studies."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

DEFAULT_ROOT = Path(__file__).resolve().parent.parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source(root, path, policy):
    raw = (root / path).read_bytes()
    value = json.loads(raw)
    require(value.get('policy') == policy, 'Unexpected policy: ' + path)
    return value, {'path': path, 'sha256': hashlib.sha256(raw).hexdigest()}


def check_method_counts(methods, keys, expected, label):
    for name, method in methods.items():
        total = sum(method[key] for key in keys)
        require(total == expected, f'{label} method counts differ for {name}')


def check_delta(value, methods, left, right, label):
    expected = methods[left]['credit'] - methods[right]['credit']
    require(math.isclose(value, expected, rel_tol=0.0, abs_tol=1e-12),
            f'{label} does not match method credits')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, default=DEFAULT_ROOT)
    root = parser.parse_args().evaluation_root.resolve()
    prior_script = root / 'hbq-cross-dataset-evidence-matrix-v1/build_public_index_v7.py'
    prior = json.loads(subprocess.run([sys.executable, str(prior_script), '--evaluation-root', str(root)],
                                      check=True, capture_output=True, text=True, encoding='utf-8').stdout)
    require(prior.get('schema') == 'cwr_selected_public_evidence_index_v7', 'Unexpected prior index')

    sensory, sensory_ref = source(root, 'hbq-poetry-sensory-reader-20261216/aggregate.json',
                                  'poetry_sensory_reader_public_v1')
    imagery, imagery_ref = source(root, 'hbq-poetry-imagery-expansion-20261221/aggregate.json',
                                  'on006648_imagery_expansion_aggregate_v1')
    confidence, confidence_ref = source(root, 'hbq-poetry-imagery-expansion-20261221/confidence-secondary.json',
                                        'on006648_confidence_secondary_v1')
    ablation, ablation_ref = source(root, 'cardillo-sentence-imageability-ablation-20261221/aggregate.json',
                                    'cardillo_sentence_imageability_ablation_aggregate_v1')

    require(sensory.get('run_state') == 'completed', 'Sensory reader study is not completed')
    primary_name = sensory['primary_panel']
    require(primary_name in sensory['panels'], 'Sensory primary panel is missing')
    for name, panel in sensory['panels'].items():
        pairs = panel['common_pairs']
        strict = pairs['strict_reader_pairs']
        ties = pairs['reader_ties']
        require(strict + ties == pairs['eligible_pairs_including_reader_ties'],
                f'Sensory pair counts differ for {name}')
        require(panel['planned_pairs'] == pairs['eligible_pairs_including_reader_ties'],
                f'Sensory planned pairs differ for {name}')
        require(panel['common_available_poems'] == panel['planned_poems'] == panel['reader_means_available'],
                f'Sensory poem counts differ for {name}')
        require(panel['pairs_unavailable_on_common_support'] == 0,
                f'Sensory common support is incomplete for {name}')
        check_method_counts(pairs['methods'], ('agree', 'reverse', 'ties'), strict, f'sensory {name}')
        for comparator, delta in pairs['sensory_minus'].items():
            check_delta(delta, pairs['methods'], 'sensory', comparator, f'sensory {name} {comparator}')
    primary = sensory['panels'][primary_name]
    require(sensory['reader_values_opened_only_for_model_complete_cases'] == primary['common_available_poems'],
            'Sensory opened-case count differs')

    require(imagery['common_poems'] == imagery['planned_poems'], 'Imagery poem coverage differs')
    require(imagery['common_strict_reader_pairs'] + imagery['reader_ties'] == imagery['planned_pairs'],
            'Imagery pair counts differ')
    check_method_counts(imagery['methods'], ('agree', 'reverse', 'ties'),
                        imagery['common_strict_reader_pairs'], 'imagery')
    check_delta(imagery['direct_minus']['cwr'], imagery['methods'], 'direct', 'cwr', 'imagery direct-minus-cwr')
    check_delta(imagery['direct_minus']['words'], imagery['methods'], 'direct', 'words', 'imagery direct-minus-words')
    require(imagery['model_arm_dispositions']['cwr']['SCORED'] == imagery['common_poems'],
            'Imagery CWR disposition differs')
    require(imagery['model_arm_dispositions']['direct']['admitted'] == imagery['common_poems'],
            'Imagery direct disposition differs')

    shared = ('plan_sha256', 'predictions_sha256', 'references_sha256',
              'execution_instruction_sha256', 'freezer_sha256', 'frozen_plan_instruction_sha256')
    for field in shared:
        require(confidence[field] == imagery[field], f'Imagery confidence binding differs: {field}')
    require(confidence['planned_poems'] == imagery['planned_poems'], 'Confidence planned poems differ')
    require(confidence['common_poems'] == imagery['common_poems'], 'Confidence common poems differ')
    require(confidence['strict_pairs'] == imagery['common_strict_reader_pairs'], 'Confidence strict pairs differ')
    require(confidence['reader_ties'] == imagery['reader_ties'], 'Confidence reader ties differ')
    check_method_counts(confidence['methods'], ('agree', 'oppose', 'tie'), confidence['strict_pairs'], 'confidence')
    for comparator in ('canonical', 'direct', 'words'):
        check_delta(confidence['confidence_minus'][comparator], confidence['methods'], 'confidence', comparator,
                    f'confidence minus {comparator}')
    for name, source_name in (('canonical', 'cwr'), ('direct', 'direct'), ('words', 'words')):
        require(math.isclose(confidence['methods'][name]['credit'], imagery['methods'][source_name]['credit'],
                             rel_tol=0.0, abs_tol=1e-12),
                f'Confidence method credit differs for {name}')
    for label, payload in (('imagery', imagery['joint_bootstrap']), ('confidence', confidence['poem_bootstrap'])):
        require(payload['valid'] == payload['replicates'] and payload['undefined'] == 0,
                f'{label} bootstrap has undefined draws')

    require(ablation['planned_cases'] == ablation['common_items'], 'Ablation case coverage differs')
    require(ablation['coverage_fraction'] == 1.0 and ablation['missing_item_ordinals'] == [],
            'Ablation case coverage is incomplete')
    require(ablation['model_arm_dispositions']['ablation']['admitted'] == ablation['common_items'],
            'Ablation arm disposition differs')
    require(ablation['model_arm_dispositions']['direct']['admitted'] == ablation['common_items'],
            'Ablation direct disposition differs')
    check_method_counts(ablation['methods'], ('agree', 'reverse', 'ties'),
                        ablation['common_strict_reader_pairs'], 'ablation')
    for name, (left, right) in {
        'ablation_minus_direct': ('ablation', 'direct'),
        'ablation_minus_words': ('ablation', 'words'),
        'direct_minus_words': ('direct', 'words'),
    }.items():
        check_delta(ablation['deltas'][name], ablation['methods'], left, right, f'ablation {name}')
    require(ablation['matched_pair_comparisons']['pairs_with_both_forms_common'] == ablation['planned_pairs'],
            'Ablation matched-pair coverage differs')
    require(ablation['matched_pair_comparisons']['planned_source_pairs'] == ablation['planned_pairs'],
            'Ablation planned source pairs differ')
    require(ablation['qualitative_review']['total'] == ablation['common_items']
            and sum(ablation['qualitative_review']['counts'].values()) == ablation['qualitative_review']['total'],
            'Ablation qualitative review counts differ')
    overall = ablation['joint_bootstrap']['buckets']['overall']
    require(overall['valid_replicates'] == ablation['joint_bootstrap']['replicates']
            and overall['undefined_replicates'] == 0, 'Ablation overall bootstrap has undefined draws')

    sensory_panels = {}
    for name, panel in sensory['panels'].items():
        pairs = panel['common_pairs']
        sensory_panels[name] = {
            'planned_poems': panel['planned_poems'],
            'common_available_poems': panel['common_available_poems'],
            'common_strict_reader_pairs': pairs['strict_reader_pairs'],
            'reader_ties': pairs['reader_ties'],
            'methods': pairs['methods'],
            'sensory_minus': pairs['sensory_minus'],
        }

    output = {
        'schema': 'cwr_selected_public_evidence_index_v8',
        'base_index_v7': prior,
        'poetry_sensory_reader_20261216': {
            'primary_panel': primary_name,
            'development_screen': primary['development_screen'],
            'main_eeg_tsv_verified_in_projection': sensory['main_eeg_tsv_verified_in_projection'],
            'panels': sensory_panels,
            'primary_support_distributions': primary['common_support_distributions'],
            'primary_conditional_poem_bootstrap': primary['conditional_poem_bootstrap'],
            'sources': [sensory_ref],
            'limitations': sensory['limits'],
        },
        'poetry_imagery_expansion_20261221': {
            'planned_poems': imagery['planned_poems'],
            'common_poems': imagery['common_poems'],
            'planned_pairs': imagery['planned_pairs'],
            'common_strict_reader_pairs': imagery['common_strict_reader_pairs'],
            'reader_ties': imagery['reader_ties'],
            'valid_reader_ratings': imagery['valid_reader_ratings'],
            'reader_dispositions': imagery['reader_dispositions'],
            'valid_readers_per_model_complete_poem': imagery['valid_readers_per_model_complete_poem'],
            'development_screen': imagery['development_screen'],
            'methods': imagery['methods'],
            'direct_minus': imagery['direct_minus'],
            'joint_bootstrap': imagery['joint_bootstrap'],
            'scale': imagery['scale'],
            'execution_instruction_sha256': imagery['execution_instruction_sha256'],
            'frozen_plan_instruction_sha256': imagery['frozen_plan_instruction_sha256'],
            'executed_instruction_matches_frozen_plan': (
                imagery['execution_instruction_sha256'] == imagery['frozen_plan_instruction_sha256']),
            'confidence_secondary': {
                'common_poems': confidence['common_poems'],
                'strict_pairs': confidence['strict_pairs'],
                'reader_ties': confidence['reader_ties'],
                'secondary_screen': confidence['secondary_screen'],
                'methods': confidence['methods'],
                'confidence_minus': confidence['confidence_minus'],
                'poem_bootstrap': confidence['poem_bootstrap'],
            },
            'sources': [imagery_ref, confidence_ref],
            'limitations': imagery['limitations'] + confidence['limits'],
        },
        'cardillo_sentence_imageability_ablation_20261221': {
            'planned_cases': ablation['planned_cases'],
            'common_items': ablation['common_items'],
            'coverage_fraction': ablation['coverage_fraction'],
            'missing_item_ordinals': ablation['missing_item_ordinals'],
            'planned_pairs': ablation['planned_pairs'],
            'common_strict_reader_pairs': ablation['common_strict_reader_pairs'],
            'human_ties_overall': ablation['human_ties_overall'],
            'development_screen': ablation['development_screen'],
            'screen_criteria': ablation['screen_criteria'],
            'methods': ablation['methods'],
            'deltas': ablation['deltas'],
            'overall_bootstrap': overall,
            'matched_pair_comparisons': ablation['matched_pair_comparisons'],
            'within_form': ablation['within_form'],
            'within_form_modality': ablation['within_form_modality'],
            'scale': ablation['scale'],
            'qualitative_review': ablation['qualitative_review'],
            'sources': [ablation_ref],
            'limitations': ablation['limitations'],
        },
        'scope': ('Selected published aggregates, with dependent and differing populations, scales and units; '
                  'the 27-poem and 28-poem on006648 studies are development work on the same source and are not '
                  'independent, the Cardillo study is sentence-level, and none is a pooled leaderboard, independent '
                  'confirmation or full project census.'),
    }
    sys.stdout.buffer.write((json.dumps(output, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
