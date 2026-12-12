"""Extend the selected public evidence index without summing overlapping cohorts."""
import argparse
import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
EXTRA = {
    'psychdepth_ladder': 'hbq-psychdepth-ladder-reader-development-v1/aggregate.json',
    'poetry_ladder': 'hbq-poetry-ladder-development-v1/aggregate.json',
    'fiction_scale': 'hbq-fiction-eval-scale-development-v1/aggregate.json',
    'storyboard_controls': 'hbq-storyboard-exposed-controls-v1/aggregate.json',
    'storyboard_raters': 'hbq-storyboard-exposed-controls-v1/rater-sensitivity-v1.json',
    'psychdepth_domain_sensitivity': 'hbq-psychdepth-domain-sensitivity-v1/aggregate.json',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    root = args.evaluation_root
    base_path = root / 'hbq-cross-dataset-evidence-matrix-v1/build_public_index.py'
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        runpy.run_path(str(base_path), run_name='__main__')
    base = json.loads(output.getvalue())
    if base['schema'] != 'cwr_selected_public_evidence_index_v1':
        raise ValueError('Unexpected base index')
    sources, docs = {}, {}
    for name, relative in EXTRA.items():
        raw = (root / relative).read_bytes()
        docs[name] = json.loads(raw)
        sources[name] = {'path': relative, 'sha256': hashlib.sha256(raw).hexdigest()}
    p, poetry, fiction = (docs[k] for k in ('psychdepth_ladder', 'poetry_ladder', 'fiction_scale'))
    storyboard, sensitivity = docs['storyboard_controls'], docs['psychdepth_domain_sensitivity']
    if (p['stories'] != 51 or p['candidate_score_changes'] != 0
            or poetry['completed_poems_replayed'] != 11 or poetry['poems_with_changed_observed_score'] != 0
            or fiction['completed_cases'] != 3 or fiction['candidate_projection_changed_cases'] != 0
            or storyboard['complete_rows'] != 46 or sensitivity['cases'] != 51):
        raise ValueError('Unexpected source summary')
    result = {
        'schema': 'cwr_selected_public_evidence_index_v2',
        'scope': 'Selected published summaries, not the complete program census or a release decision.',
        'base_index_v1': base,
        'additional_sources': sources,
        'candidate_development': {
            'psychdepth': p,
            'poetry': poetry,
            'fiction_eval': fiction,
            'interpretation': 'Current-runtime projections reuse existing verdicts; these cohorts overlap other indexed reports.',
        },
        'storyboard_exposed_controls': {
            'aggregate': storyboard,
            'rater_sensitivity': docs['storyboard_raters'],
            'interpretation': 'Same 46 exposed cases; source metrics, not CWR predictions or independent confirmation.',
        },
        'psychdepth_domain_sensitivity': sensitivity,
        'limitations': [
            'Additional rows share cases and references with the base index; do not add counts as independent samples.',
            'These records project published aggregates and do not replay their original analyses or establish provider provenance.',
            'Different constructs, populations and missingness prevent a common leaderboard or promotion claim.',
            'Published and private studies remain omitted; missing evidence is not zero.',
        ],
    }
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
