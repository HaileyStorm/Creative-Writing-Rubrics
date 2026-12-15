"""Extend the selected competitor index with the imagery and SNaC results."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

PINS = {
    'hbq-poetry-imagery-counterfactual-20261215/aggregate-v1.json': 'a3f056afd37a83cad2233832f5b580875df5ecca0b9e5de94e4aac7dcf0a7fa9',
    'hbq-poetry-imagery-counterfactual-20261215/recount-v1.json': '165e7227df9114297fccbd516284decdffe65086f504b5b875c19d919056d303',
    'hbq-snac-segment-coherence-20261215/analysis-v1.json': '127cf918758cc97886c3f5ef20e657e6a711acb8bb325c745727e2550c9af952',
    'hbq-snac-segment-coherence-20261215/recount-v1.json': '4be943a2911b6fad0f3c624a9f000ba10f4f7b1f78e7d6c3cc3d140246473aa5',
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', required=True, type=Path)
    root = parser.parse_args().evaluation_root.resolve()
    prior = json.loads(subprocess.run(
        [sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v15.py'),
         '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if prior['schema'] != 'cwr_selected_competitor_index_v15':
        raise ValueError('Previous index differs')
    records = {}
    for name, pin in PINS.items():
        raw = (root / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin:
            raise ValueError('Source changed: ' + name)
        records[name] = json.loads(raw)

    a = records['hbq-poetry-imagery-counterfactual-20261215/aggregate-v1.json']
    r = records['hbq-poetry-imagery-counterfactual-20261215/recount-v1.json']
    if (a['planned_cases'], a['quote_cases'], a['matched_pairs'], a['human_ties'],
        a['missing_pairs']) != (26, r['quote_cases'], r['matched_strict_pairs'],
                                r['human_ties'], r['missing_pairs']):
        raise ValueError('Imagery coverage differs')
    for method, counts in r['counts'].items():
        n = sum(counts.values())
        expected = 24 if method == 'pairwise' else 12
        credit = (counts.get('agree', 0) + counts.get('tie', 0) / 2) / n
        if n != expected or abs(a['mean_credit'][method] - credit) > 1e-12:
            raise ValueError('Imagery pair partition differs: ' + method)
        if method != 'pairwise' and a['model_ties'][method] != counts.get('tie', 0):
            raise ValueError('Imagery tie count differs: ' + method)
    if sum(int(n) for n in r['candidate_distribution'].values()) != a['candidate_score_distribution']['available']:
        raise ValueError('Imagery distribution differs')

    s = records['hbq-snac-segment-coherence-20261215/analysis-v1.json']
    t = records['hbq-snac-segment-coherence-20261215/recount-v1.json']
    for name, vote in (('primary', '1'), ('votes_at_least_2', '2')):
        x, y = s[name], t['results'][vote]
        if (x['total'], x['exclusions_and_eligible']['eligible'],
            x['exclusions_and_eligible']['no_reference_mark'],
            x['exclusions_and_eligible']['ambiguous_or_missing_reference']) != (
                24, y['eligible'], y['no_mark'], y['unusable_reference']):
            raise ValueError('SNaC coverage differs: ' + name)
        if x['segment_classes'] != y['classes']:
            raise ValueError('SNaC classes differ: ' + name)
        for method in ('cwr', 'direct', 'whole_segment'):
            if abs(x['macro'][method]['f1'] - y['macro_f1'][method]) > 1e-12:
                raise ValueError('SNaC F1 differs: ' + name + '/' + method)
        for method in ('cwr', 'direct'):
            c = x['classification'][method]
            if c['marked_correct'] + c['unmarked_correct'] != y['correct'][method]:
                raise ValueError('SNaC classification differs: ' + name + '/' + method)
        if x['classification']['all_marked']['marked_correct'] != y['correct']['all_marked']:
            raise ValueError('SNaC baseline classification differs: ' + name)

    result = {
        'schema': 'cwr_selected_competitor_index_v16', 'base_index_v15': prior,
        'additional_sources': {name: {'sha256': pin} for name, pin in PINS.items()},
        'imagery_counterfactual': a, 'imagery_pair_recount': r,
        'snac_segment_coherence': s, 'snac_interval_recount': t,
        'scope': ('Selected source-bound comparisons; SNaC localization is not whole-story quality, '
                  'and the imagery cohort overlaps earlier indexed pairs.'),
    }
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


if __name__ == '__main__':
    main()
