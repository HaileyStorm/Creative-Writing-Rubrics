"""Project precomputed scope-watch state counts, without individual judgments."""
import hashlib
import json
from pathlib import Path
import sys

EXPECTED = '72eeaebaca6441084aeba0aba5f0c3e556eb2da202271f98ae35a141f7f585f6'
STATES = {'YES', 'NO', 'NOT_APPLICABLE', 'CANNOT_ASSESS'}


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: project.py PRIVATE_AGGREGATE.json')
    raw = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('aggregate changed')
    data = json.loads(raw)
    if data['cases'] != 51 or data['subjects'] != 8 or len(data['counts']) != 8:
        raise ValueError('unexpected source population')
    for counts in data['counts'].values():
        if set(counts) != STATES or any(type(x) is not int or x < 0 for x in counts.values()) or sum(counts.values()) != 51:
            raise ValueError('invalid state counts')
    print(json.dumps({'cases': data['cases'], 'counts': data['counts']},
                     sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
