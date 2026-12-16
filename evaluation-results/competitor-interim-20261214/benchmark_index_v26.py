"""Add the completed natural-story follow-up to the selected comparison index."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

PINS = {
    'previous': '017b44bb8945ffa77841b4d4dc4f25dbdb7d22a6f4462a288b47d5d94de4f647',
    'followup': '24bf66fde1e98524e2b1564185ed7649378d867994123166265d7c554f5e3804',
    'reader_diagnostic': '3d7923473133a6c89db34a23675bd915a6b2eecaac3aed60a1386bbbcf27591c',
}


def checked(path, name):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('Changed source: ' + name)
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    prior_path = root / 'competitor-interim-20261214/benchmark_index_v25.py'
    checked(prior_path, 'previous')
    prior = json.loads(subprocess.run([sys.executable, str(prior_path), '--evaluation-root', str(root)],
                                      check=True, capture_output=True).stdout)
    if prior['schema'] != 'cwr_selected_competitor_index_v25':
        raise ValueError('Prior index differs')
    folder = root / 'shared-character-natural-followup-20261216'
    a = json.loads(checked(folder / 'aggregate.json', 'followup'))
    b = json.loads(checked(folder / 'reader-reliability-v2.json', 'reader_diagnostic'))
    c = a['counts']
    if (a['planned_cases'], a['completed_cases'], a['cases_with_both_predictions'],
        a['cases_with_valid_reference'], c['planned_pairs'], c['common_strict_pairs'],
        c['reference_ties']) != (32, 32, 32, 32, 496, 468, 28):
        raise ValueError('Follow-up coverage differs')
    credits = {}
    for name, row in a['methods'].items():
        if row['match'] + row['tie'] + row['opposition'] != c['common_strict_pairs']:
            raise ValueError('Follow-up pair partition differs: ' + name)
        credit = Fraction(2 * row['match'] + row['tie'], 2 * c['common_strict_pairs'])
        if credit != Fraction(row['credit']):
            raise ValueError('Follow-up pair credit differs: ' + name)
        credits[name] = credit
    if set(credits) != {'direct', 'direct_then_seven', 'direct_then_longer', 'seven', 'longer'}:
        raise ValueError('Follow-up methods differ')
    if (c['direct_ties'] != 298 or c['seven_resolves_direct_tie'] + c['seven_leaves_direct_tie'] != c['direct_ties']):
        raise ValueError('Tie resolution differs')
    passed = credits['direct_then_seven'] - credits['direct'] >= Fraction(3, 100) and credits['direct_then_seven'] - credits['direct_then_longer'] >= Fraction(3, 100)
    if a['screen'] != ('passed' if passed else 'failed'):
        raise ValueError('Follow-up screen differs')
    if (b['cases'], b['ratings'], b['strict_rating_pair_slots'], b['tied_rating_pair_slots'],
        b['inputs_sha256']['aggregate.json']) != (32, 199, 13578, 5593, PINS['followup']):
        raise ValueError('Reader diagnostic coverage differs')
    for name, row in b['methods'].items():
        if row['agree'] + row['tie'] + row['oppose'] != b['strict_rating_pair_slots']:
            raise ValueError('Reader-slot partition differs: ' + name)
        if Fraction(row['credit']) != Fraction(2 * row['agree'] + row['tie'], 2 * b['strict_rating_pair_slots']):
            raise ValueError('Reader-slot credit differs: ' + name)
    result = {'schema': 'cwr_selected_competitor_index_v26', 'base_index_v25': prior,
              'shared_character_natural_followup': {'source_sha256': PINS['followup'], 'values': a},
              'shared_character_reader_diagnostic': {'source_sha256': PINS['reader_diagnostic'], 'values': b},
              'scope': 'Selected source-bound comparisons; neither a complete benchmark nor a pooled leaderboard.',
              'limitations': 'The reader diagnostic is post-hoc on the same stories and ratings; paired slots and random splits are dependent. Peer means are not a human ceiling. The index checks public aggregates, not private inputs or provider identity.'}
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode())


if __name__ == '__main__':
    main()
