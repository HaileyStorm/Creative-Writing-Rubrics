"""Summarize possible Windows-1252 interpretations of saved C1 characters."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import unicodedata

def read(path, pin):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError('Changed source: ' + path.name)
    return raw

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--visual-root', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    root = a.visual_root / 'psychdepth-input-extractor-20261203/inputs-v1'
    source = read(a.visual_root / 'psychdepth-inputs-20261203/study_stories.csv',
                  '7a6b8b09be0fe758262a82df160c433a41295c5e2c08c57d557d6f67cd2b7fca')
    manifest = json.loads(read(root / 'manifest.json', 'ca78a0ed227116f18be2eddd5a7d7722b1eeebff883e5c87e6d6be10f24cf7a2'))
    inv = json.loads(read(a.visual_root / 'psychdepth-practical-20261208/verified-predictions/manifest-known-through-061.json', '8e0bb85e7cdf1d5872ecfdbd83153ab4a037e18956ec8c592d87b3a993988cc3'))
    selected = {row['case'] for row in inv['records'] if row['case'] >= 5}
    rows = [row for row in manifest['entries'] if row['ordinal'] in selected]
    if len(rows) != 51 or len(selected) != 51:
        raise ValueError('Selected cohort differs')
    occurrences, story_categories = Counter(), Counter()
    n_c1 = 0
    for row in rows:
        field = row['fields']['text']
        text = read(root / field['relative_path'], field['UTF8_file']['sha256']).decode('utf-8')
        start, end = field['source_CSV_span']
        field_raw = source[start:end]
        if hashlib.sha256(field_raw).hexdigest() != field['source_CSV_field']['sha256']:
            raise ValueError('Source CSV field differs')
        unquoted = field_raw[1:-1].replace(b'""', b'"') if field_raw.startswith(b'"') else field_raw
        if hashlib.sha256(unquoted).hexdigest() != field['unquoted_source_bytes']['sha256'] or text.encode('latin-1') != unquoted:
            raise ValueError('Frozen text differs from source bytes')
        seen = set()
        for ch in text:
            if 0x80 <= ord(ch) <= 0x9f:
                try:
                    label = unicodedata.name(bytes([ord(ch)]).decode('cp1252'))
                except UnicodeDecodeError:
                    label = 'UNDEFINED IN CP1252'
                occurrences[label] += 1
                seen.add(label)
        story_categories.update(seen)
        n_c1 += bool(seen)
    result = {'policy': 'psychdepth_c1_cp1252_category_census_v1', 'stories': len(rows),
              'stories_with_c1': n_c1,
              'source_fields_matching_frozen_latin1': len(rows),
              'occurrences_by_candidate_character': dict(sorted(occurrences.items())),
              'stories_by_candidate_character': dict(sorted(story_categories.items())),
              'limitations': ['CP1252 mappings are hypothetical; they do not prove source intent or what readers saw.',
                              'Counts describe selected already-exposed inputs, not changed verdicts or an encoding intervention.']}
    data = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    with a.output.open('xb') as f:
        f.write(data)
    print(json.dumps({'sha256': hashlib.sha256(data).hexdigest()}))

if __name__ == '__main__':
    main()
