"""Add the Kyoto author conditions and reader-imagery study to the selected index."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

PINS = {
    'previous': '46c13e53b41dbd98f4e27a9ab22f62d01fb3c44c3dc375524a5da678aab34d3d',
    'kyoto': 'edf38eeda6952a54327cb9269d1656846e9233cc6a2d3aadbc4b4b5660662b30',
    'imagery': 'cbd3abb377d112fe5883566f79a827502d1c58948ee20071ba81527dcedab38d',
    'direct_length': '560aa49e765094c1a09341362ba5047351c1a9293f792eb257313ecce1c5c788',
}

def read_pinned(path, key):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[key]: raise ValueError('Changed source: ' + key)
    return raw

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    previous_path = root / 'competitor-interim-20261214/benchmark_index_v27.py'
    read_pinned(previous_path, 'previous')
    prior = json.loads(subprocess.run([sys.executable, str(previous_path), '--evaluation-root', str(root)],
                                      check=True, capture_output=True).stdout)
    if prior['schema'] != 'cwr_selected_competitor_index_v27': raise ValueError('Prior index differs')
    kyoto = json.loads(read_pinned(root / 'hbq-kyoto-author-reader-20261216/result.json', 'kyoto'))
    imagery = json.loads(read_pinned(root / 'hbq-poetry-sensory-reader-20261216/aggregate.json', 'imagery'))
    length = json.loads(read_pinned(root / 'hbq-poetry-sensory-reader-20261216/direct-length.json', 'direct_length'))
    conditions = kyoto['model_conditions']
    if ((kyoto['human_rows'], kyoto['stories'], len(conditions)) != (115, 12, 20)
            or len({c['label'] for c in conditions}) != 20):
        raise ValueError('Kyoto coverage differs')
    for condition in conditions:
        if condition['n'] != 12 or set(condition['axes']) != {'O_Enjoyment', 'V_Style'}:
            raise ValueError('Kyoto condition coverage differs')
        for axis in condition['axes'].values():
            for name, total in (('all_pairs', 66), ('within_topic_pairs', 18)):
                row = axis[name]
                strict = row['pairs'] - row['reference_ties']
                if (row['pairs'] != total or row['same'] + row['opposite'] + row['model_ties'] != strict
                        or not math.isclose(row['tie_half_credit'],
                                            (row['same'] + row['model_ties']/2)/strict, rel_tol=0, abs_tol=1e-12)):
                    raise ValueError('Kyoto pair partition differs')
    panel = imagery['panels']['all_behavioral']
    pairs = panel['common_pairs']
    if ((panel['planned_poems'], panel['common_available_poems'], panel['valid_reader_poem_observations'],
         pairs['strict_reader_pairs'], pairs['reader_ties'], panel['development_screen']) != (27, 27, 1333, 351, 0, 'fail')
            or imagery['replayed_native_receipts'] != 81):
        raise ValueError('Reader-imagery coverage differs')
    for row in pairs['methods'].values():
        if (row['agree'] + row['ties'] + row['reverse'] != 351
                or not math.isclose(row['credit'], (row['agree'] + row['ties']/2)/351, rel_tol=0, abs_tol=1e-12)):
            raise ValueError('Reader-imagery pair partition differs')
    part = length['prediction_direction_partition']
    if (length['matched_poems'] != 27 or length['strict_reader_pairs'] != 351
            or sum(part[k] for k in ('both_tie', 'direct_tie_only', 'opposite_order', 'same_order', 'words_tie_only')) != 351
            or part['opposite_direct_agree'] + part['opposite_words_agree'] != part['opposite_order']
            or not math.isclose(length['direct_minus_words_credit'],
                                pairs['methods']['direct']['credit'] - pairs['methods']['words']['credit'], rel_tol=0, abs_tol=1e-12)):
        raise ValueError('Direct-versus-length accounting differs')
    result = {
        'schema': 'cwr_selected_competitor_index_v28', 'base_index_v27': prior,
        'kyoto_author_conditions': {'source_sha256': PINS['kyoto'], 'values': kyoto,
            'comparability': 'Same 12 story identities, but model/CWR input bytes, topic/tone context and historical model execution are not matched or authenticated.'},
        'reader_imagery': {'source_sha256': PINS['imagery'], 'values': imagery,
            'direct_length_sha256': PINS['direct_length'], 'direct_length': length,
            'comparability': 'Held-out items from a previously studied source and potentially shared readers; distinct imagery constructs and dependent poem pairs.'},
        'scope': 'Selected source-bound comparisons; not a complete benchmark or a pooled leaderboard.',
        'limits': 'Index checks public aggregate geometry and arithmetic, not private inputs, individual ratings, historical provider execution or independent confirmation.',
    }
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode())

if __name__ == '__main__': main()
