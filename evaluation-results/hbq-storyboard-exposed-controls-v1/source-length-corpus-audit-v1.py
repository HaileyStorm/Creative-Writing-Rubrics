"""Audit source text lengths without loading human-reference ratings."""
import hashlib
import json
import math
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit('usage: source-length-corpus-audit-v1.py <private-storyboard-directory>')
root = Path(sys.argv[1]).resolve()
source = root / 'StoryboardData.source.sav'
digest = hashlib.sha256(source.read_bytes()).hexdigest()
if digest != 'c4bb0b736323879b02eb5e4a66cf9c797b4b273834c16142dbb6f34070460916':
    raise ValueError('Unexpected source bytes')
sys.path.insert(0, str(root / 'reader-deps'))
import pyreadstat

data, _ = pyreadstat.read_sav(str(source), usecols=['text', 'WordCount'], output_format='dict')
texts, lengths = data['text'], data['WordCount']
if len(texts) != 411 or len(lengths) != 411:
    raise ValueError('Unexpected source row count')
invalid = codepoints = whitespace = 0
for text, length in zip(texts, lengths):
    if not isinstance(text, str) or not isinstance(length, (int, float)) or not math.isfinite(length):
        invalid += 1
        continue
    codepoints += length == len(text)
    whitespace += length == len(text.split())
result = {
    'policy': 'storyboard_source_length_corpus_audit_v1',
    'source_sha256': digest,
    'rows': len(texts),
    'invalid_or_missing': invalid,
    'source_field_equals_decoded_python_codepoints': codepoints,
    'source_field_equals_whitespace_word_count': whitespace,
    'fields_decoded': ['text', 'WordCount'],
    'limitations': [
        'Decoded Python codepoint counts are not necessarily bytes or grapheme counts.',
        'This audit does not establish how the paper computed its separate benchmark.',
        'No individual text, identifier or human rating is included in this output.',
    ],
}
sys.stdout.buffer.write((json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode('utf-8'))
