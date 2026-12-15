"""Add matched HANNA text controls to the selected competitor index."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

SOURCE_SHA256 = '79468b15b800cbfe035b37a4559e379fbb82966498becebe2ef2394e465f43f2'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evaluation-root', type=Path, required=True)
    root = parser.parse_args().evaluation_root.resolve()
    previous = json.loads(subprocess.run(
        [sys.executable, str(root / 'competitor-interim-20261214/benchmark_index_v19.py'),
         '--evaluation-root', str(root)], check=True, capture_output=True).stdout)
    if previous['schema'] != 'cwr_selected_competitor_index_v19':
        raise ValueError('Previous index differs')
    raw = (root / 'hbq-hanna-saved-text-controls-20261215/aggregate.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError('HANNA aggregate changed')
    source = json.loads(raw)
    if (source['policy'], source['stories'], source['original_planned_stories'],
            source['prompt_groups']) != ('hanna_matched10_saved_controls_v1', 10, 12, 7):
        raise ValueError('Study identity or coverage differs')
    for population, sizes in (('all_pairs', {'composite': (45, 43), 'coherence': (45, 39)}),
                              ('same_prompt', {'composite': (3, 2), 'coherence': (3, 2)})):
        for axis, (planned, strict) in sizes.items():
            section = source[population][axis]
            if (section['planned_pairs'], section['strict_pairs'],
                    section['human_ties_excluded']) != (planned, strict, planned - strict):
                raise ValueError('Pair denominator differs')
            if set(section['methods']) != {'cwr', 'compact', 'length', 'ttr', 'adjacent_similarity'}:
                raise ValueError('Methods differ')
            for item in section['methods'].values():
                if sum(item[k] for k in ('agree', 'opposite', 'tie')) != strict:
                    raise ValueError('Pair partition differs')
                if abs(item['credit'] - (item['agree'] + item['tie'] / 2) / strict) > 1e-12:
                    raise ValueError('Pair credit differs')
    result = {'schema': 'cwr_selected_competitor_index_v20', 'base_index_v19': previous,
              'hanna_saved_text_controls': {'source_sha256': SOURCE_SHA256, **source}}
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


if __name__ == '__main__':
    main()
