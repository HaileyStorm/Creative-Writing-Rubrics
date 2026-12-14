"""Emit a selected comparison index from published, aggregate-only CWR evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCES = {
    'lamp': ('competitor-interim-20261214/lamp_partial_summary.json', ('planned_groups', 'complete_groups', 'planned_majority_pairs_per_arm', 'observed_majority_pairs_per_arm', 'availability_conditioned_arm_credit', 'availability_conditioned_compact_minus_cwr', 'planned_compact_minus_cwr_completion_bounds', 'score_distributions_all_four_admitted_profiles', 'limits')),
    'ttcw': ('hbq-sol-ttcw-initial-development-20261026/aggregates.json', ('coverage', 'hbq_pair_specific_associations', 'same_28_score_distributions', 'pairwise_expert_derived_agreement', 'uncertainty')),
    'ttcw_features': ('hbq-ttcw-saved-coherence-v1/aggregate.json', ('cohorts', 'limitations')),
    'psychdepth_primary': ('hbq-psychdepth-reader-alignment-v1/public-primary-v1.json', ('denominators', 'slot_counts', 'conditional_equal_premise_pds_minus_cwr', 'missing_data_completion_lower', 'missing_data_completion_upper', 'limitations')),
    'psychdepth_correlations': ('hbq-psychdepth-reader-alignment-v1/matched-reader-association-final.json', ('matched_stories', 'readers', 'spearman_vs_five_reader_mean', 'individual_reader_spearman_range', 'interpretation')),
    'psychdepth_lexical': ('hbq-psychdepth-reader-alignment-v1/lexical-controls-v1.json', ('completed_stories', 'reader_slots', 'same_premise_pairs', 'methods', 'limitations')),
    'psychdepth_saturation': ('hbq-psychdepth-reader-alignment-v1/dimension-saturation-v1.json', ('matched_stories', 'planned_stories', 'cwr_0_to_100', 'pds_and_readers_1_to_5', 'limitations')),
    'poetry': ('hbq-poetry-reader-alignment-v1/selected-aggregate.json', ('selected_poems', 'completed_pairs', 'excluded_failed_comparator', 'poem_pairs', 'valid_reader_ratings_per_poem', 'cwr', 'direct', 'limitations')),
    'stories_in_the_wild': ('hbq-sitw-reader-pilot-v1/aggregate.json', ('planned_stories', 'available_cwr_scores', 'direct_scored_stories', 'axes', 'within_story_source_reader_agreement')),
    'wpb': ('hbq-wpb-seven-pair-development-v1/aggregate.json', ('planned_pairs', 'methods', 'direct_order_dispositions', 'limitations')),
    'hanna': ('hbq-hanna-matched10-development-v1/aggregate.json', ('planned_items', 'completed_items', 'planned_prompt_groups', 'completed_prompt_groups', 'reference_dimensions', 'equal_group_equal_dimension_normalized_mae', 'native_scale_distributions', 'limits')),
    'dryad': ('hbq-dryad-matched-methods-development-v1/summary.json', ('three_way_stories', 'three_way_pairs', 'three_way', 'four_way_stories', 'four_way_pairs', 'four_way', 'excluded_provisional_grok_stories', 'leave_one_out')),
    'arabic_poetry': ('hbq-arabic-poetry-stopped-prefix-v1/summary.json', ('scope', 'cwr_scalar', 'comparator_scalar', 'matched_comparisons', 'limitations')),
    'narradetect': ('hbq-narradetect-novel-pilot-v1/aggregate.json', ('cases', 'dimensions', 'limitations')),
    'sigma': ('hbq-sigma-human-passages-v1/aggregate.json', ('planned_cases', 'completed_cases', 'matched_dimensions', 'cwr_state_distributions', 'direct_rating_distributions', 'limitations')),
}


def load(root, name, relative, keys):
    data = (root / relative).read_bytes()
    obj = json.loads(data)
    return {'source': relative, 'sha256': hashlib.sha256(data).hexdigest(),
            'source_policy_or_schema': obj.get('policy', obj.get('schema', obj.get('schema_version'))),
            'values': {key: obj[key] for key in keys}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    studies = {name: load(root, name, path, keys) for name, (path, keys) in SOURCES.items()}
    folder = root / 'openmeva-roc-matched-development-v1'
    raw = (folder / 'aggregate-counts.json').read_bytes()
    script = folder / 'reproduce.py'
    result = subprocess.run([sys.executable, str(script)], check=True, capture_output=True, encoding='utf-8')
    data = json.loads(result.stdout)
    studies['openmeva'] = {'source': 'openmeva-roc-matched-development-v1/aggregate-counts.json',
        'sha256': hashlib.sha256(raw).hexdigest(),
        'reproducer': 'openmeva-roc-matched-development-v1/reproduce.py',
        'reproducer_sha256': hashlib.sha256(script.read_bytes()).hexdigest(),
        'values': {'primary': data['primary'], 'availability': data['availability']}}
    output = {'schema': 'cwr_selected_competitor_index_v3', 'studies': studies,
              'scope': 'Selected existing development aggregates with differing populations, metrics and overlapping cohorts; no pooled leaderboard or prospective validation.',
              'limits': 'Source hashes bind public aggregate bytes, not original provider calls or human records. Missing fields are unavailable, not zero; original reports retain interpretive limits.'}
    sys.stdout.buffer.write((json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
