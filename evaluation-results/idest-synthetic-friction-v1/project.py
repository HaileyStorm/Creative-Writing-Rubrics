"""Project saved synthetic diagnostic reports to aggregate-only counts."""
import hashlib
import json
from pathlib import Path
import sys

PINS = ('b0667dac12c151d8a258299f2a7108f4de2e2debdb9ec34d63dad8bda51c230b',
        'b67deeae663ad0f43cc485614333ec4afc0c497c3debeaf5fe5f09c9a028be9a')
if len(sys.argv) != 4:
    raise ValueError('Expected private primary report, confidence report, fresh output')
data = []
for path, pin in zip(sys.argv[1:3], PINS, strict=True):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError('Private report differs')
    data.append(json.loads(raw))
primary, confidence = data
groups = {}
for name, group in primary['descriptive'].items():
    groups[name] = {'planned_passages': group['planned_passages'],
                    'arms': group['arms'], 'by_repeat': group['by_repeat']}
out = {'policy': 'idest_friction_synthetic_aggregate_v1', 'planned_calls': primary['planned_calls'],
       'groups': groups, 'confidence_summary': confidence['summary'],
       'source_sha256': list(PINS)}
raw = (json.dumps(out, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
with Path(sys.argv[3]).open('xb') as f:
    f.write(raw)
print(hashlib.sha256(raw).hexdigest())
