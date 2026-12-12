"""Project three published development-panel aggregates without reopening inputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

SOURCES = {
    'ttcw': ('hbq-ttcw-saved-distance-v1/aggregate.json', '3e5da653046ba27489da3b54830f3426d8afc9165c2c899c326a398f2d9b50b4'),
    'psychdepth': ('hbq-psychdepth-reader-alignment-v1/lexical-controls-v1.json', '1259ae717be6af491430a90d83a5f7881bd1e5f065b994ba65aa6e10cf460d15'),
    'hanna': ('hbq-hanna-balanced24-development-v1/aggregate-coherence-feature-v1.json', '0f6db79696bc3775caf434c3f0835dfd370fa9afd9acdb17d905c2d919fb2eee'),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root', type=Path, required=True)
    args = parser.parse_args()
    root = args.repo_root / 'evaluation-results'
    docs, sources = {}, {}
    for key, (name, expected) in SOURCES.items():
        raw = (root / name).read_bytes()
        actual = sha256(raw).hexdigest()
        if actual != expected:
            raise ValueError('Changed published aggregate: ' + name)
        docs[key] = json.loads(raw)
        sources[key] = {'path': name, 'sha256': actual}
    t = docs['ttcw']['cohorts']['all_five_28']
    p, h = docs['psychdepth'], docs['hanna']
    output = {
        'policy': 'cwr_cross_panel_lexical_controls_v1', 'sources': sources,
        'panels': [
            {'panel': 'TTCW all-five development', 'stories': t['stories'],
             'group_type': 'plot', 'pair_bearing_groups': t['pair_bearing_plots'],
             'within_group_pairs': t['within_plot_pairs'],
             'reference': 'expert binary-criterion mean, not direct preference',
             'methods': {k: {'pooled_spearman': t['methods'][k]['spearman_expert_mean'],
                             'equal_group_pair_credit': t['methods'][k]['equal_plot_credit']}
                         for k in ('hbq', 'ttr')}},
            {'panel': 'PsychDepth current-runtime development subset', 'stories': p['completed_stories'],
             'group_type': 'premise', 'pair_bearing_groups': p['premises_with_pairs'],
             'within_group_pairs': p['same_premise_pairs'], 'pair_reader_slots': p['reader_slots'],
             'reference': 'five recurring nonexpert readers, mean of their five dimensions',
             'methods': {k: {'pooled_spearman': p['methods'][k]['pooled_spearman_against_reader_mean'],
                             'equal_group_pair_credit': p['methods'][k]['equal_premise_credit']}
                         for k in ('cwr', 'pds', 'words', 'ttr')}},
            {'panel': 'HANNA balanced24 coherence development', 'stories': h['stories'],
             'group_type': 'prompt', 'pair_bearing_groups': h['prompt_groups'],
             'within_group_pairs': h['prompt_groups'], 'reference_ties': h['reference_ties'],
             'reference': 'existing three-annotation mean for coherence',
             'methods': {k: {'pooled_spearman': h['methods'][k]['spearman_reference'],
                             'equal_group_pair_credit': h['methods'][k]['within_prompt_credit']}
                         for k in ('baseline', 'child20', 'feature', 'words', 'ttr')}},
        ],
        'limitations': [
            'Existing post-hoc selected development results; no new judgments, model calls or source analyses are performed.',
            'Reference constructs, populations, grouping and score contexts differ. Numeric rows are not a common leaderboard or pooled effect.',
            'HANNA baseline and child20 are direct six-dimension judgments, not full CWR; the displayed feature concerns adjacent text similarity.',
            'TTR and word counts depend on tokenization and length; see each original analysis for definitions.',
            'Shared stories, plots, raters and previous exposure limit interpretation; the individual comparisons have missing-data and selection limits.',
            'Correlations and pair credits are descriptive, not evidence of causality, independent confirmation, general superiority or promotion.',
        ],
    }
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
