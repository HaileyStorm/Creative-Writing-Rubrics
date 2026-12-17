"""Project the retained private speaker-attribution result to aggregate-only JSON."""
import argparse
import hashlib
import json
from pathlib import Path

EXPECTED = '699e25914d34b0bca2a57036e42114a55f7042162047cd43f17c0ad1378f6b03'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_result', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    raw = args.private_result.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('Private result differs from the retained result')
    result = json.loads(raw)
    works = result['works']
    if len(works) != 8 or any(w['reference_state'] != 'available' for w in works):
        raise ValueError('Reference coverage differs')
    arms = ('direct', 'cue', 'baseline')
    unmatched = {a: {} for a in arms}
    for w in works:
        for a in arms:
            for status, n in w['unmatched_prediction_counts'][a].items():
                unmatched[a][status] = unmatched[a].get(status, 0) + n
    aggregate = {
        'policy': 'litbank_speaker_attribution_aggregate_v1',
        'private_result_sha256': EXPECTED,
        'planned_works': 8,
        'usable_works': result['reference_usable_works'],
        'source_candidates_uncapped': sum(w['uncapped_candidates'] for w in works),
        'source_candidates_selected': sum(w['selected'] for w in works),
        'released_gold_quotes': sum(w['gold_quotes'] for w in works),
        'exact_gold_uncapped': sum(w['gold_exact_uncapped'] for w in works),
        'exact_gold_selected': result['matched_candidates'],
        'gold_not_selected': sum(w['gold_not_selected'] for w in works),
        'selected_unmatched': sum(w['unmatched_selected'] for w in works),
        'selected_partial_overlaps': sum(w['unmatched_partial_overlap'] for w in works),
        'pooled_counts': result['pooled_counts'],
        'pooled_metrics': result['pooled_metrics'],
        'valid_both_counts': result['valid_both_counts'],
        'paired_transitions': result['paired_transitions'],
        'unmatched_prediction_counts': unmatched,
        'cue_minus_direct_work_bootstrap_95': result['cue_minus_direct_work_bootstrap_95'],
        'bootstrap_seed': result['bootstrap_seed'],
        'bootstrap_draws': result['bootstrap_draws'],
        'advancement_screen': result['advancement_screen'],
    }
    data = (json.dumps(aggregate, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as out:
        out.write(data)
    print(hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    main()
