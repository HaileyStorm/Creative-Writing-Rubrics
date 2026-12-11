"""Project a pinned aggregate; does not reconstruct private study inputs."""
from hashlib import sha256
import json
from pathlib import Path
import sys

raw = Path(sys.argv[1]).read_bytes()
if sha256(raw).hexdigest() != '0f6db79696bc3775caf434c3f0835dfd370fa9afd9acdb17d905c2d919fb2eee':
    raise ValueError('Aggregate bytes differ')
data = json.loads(raw)
if data['stories'] != 48 or data['prompt_groups'] != 24 or data['reference_ties'] != 6:
    raise ValueError('Panel summary differs')
sys.stdout.buffer.write(raw)
