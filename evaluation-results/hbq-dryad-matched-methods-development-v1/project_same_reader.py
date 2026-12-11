"""Project previously retained Dryad same-reader aggregates without source ratings."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

SOURCE_SHA = '12e93e0655344b203981397c38ef66ff3f59122795b6e5a85ab6d18b63f6b7c2'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Retained aggregate changed')
    source = json.loads(raw)
    large, small = source['same_reader_pairs_dev30'], source['same_reader_pairs']
    if large['stories'] != 30 or small['selected_stories'] != 12:
        raise ValueError('Selected cohort changed')
    axes = {}
    for axis in ('well_written', 'enjoyed'):
        a, b = large['axes'][axis], small['axes'][axis]
        if a['human_ties'] + a['strict_human'] != a['ballots']:
            raise ValueError('Reader ties do not account for all comparisons')
        if a['agree'] + a['reverse'] + a['model_ties_on_strict'] != a['strict_human']:
            raise ValueError('Strict comparisons do not reconcile')
        if a['pooled_strict_credit'] != (a['agree'] + a['model_ties_on_strict'] / 2) / a['strict_human']:
            raise ValueError('Pooled credit differs from counts')
        axes[axis] = {
            'dev30': {key: a[key] for key in ('ballots', 'human_ties', 'strict_human', 'agree', 'reverse',
                       'model_ties_on_strict', 'pooled_strict_credit', 'readers_with_strict_pairs',
                       'equal_reader_strict_credit')},
            'paired_dev12': {key: b[key] for key in ('ballots', 'human_ties', 'strict_human',
                             'pooled_strict_credit', 'readers_with_strict_pairs', 'equal_reader_strict_credit')},
        }
    out = {'policy': 'dryad_same_reader_public_projection_v1', 'source_aggregate_sha256': SOURCE_SHA,
           'dev30': {key: large[key] for key in ('stories', 'possible_story_pairs',
                     'distinct_story_pairs_with_shared_reader', 'readers_with_any_pair')},
           'paired_dev12': {key: small[key] for key in ('selected_stories', 'possible_story_pairs',
                             'distinct_story_pairs_with_shared_reader', 'readers_with_any_pair')},
           'axes': axes}
    encoded = (json.dumps(out, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(encoded)
    print(sha256(encoded).hexdigest())

if __name__ == '__main__':
    main()
