"""Check chapter offsets against three exact public-domain source editions."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re

from hbqrs.longform import segment_longform

SOURCES = {
    1400: (59, '9a637118af8e953e9764ec603d9b0a032883384d465acac2e27966a80cf1c6f8'),
    158: (55, '532b122b4e6a76cc556d6fdcd729b5892f5c4ce4a1b7060b9f832adfad8680dc'),
    768: (34, 'e533fe750589f0421d5d744576315f5c2b9b0d69e981179ea0551bbf134c5e02'),
}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source_dir', type=Path, help='Directory containing pg1400.txt, pg158.txt, pg768.txt')
    args = parser.parse_args()
    results = []
    for ebook, (expected, digest) in SOURCES.items():
        raw = (args.source_dir / f'pg{ebook}.txt').read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f'Source bytes differ for {ebook}')
        source = raw.decode('utf-8-sig')
        begin = source.index('*** START OF THE PROJECT GUTENBERG EBOOK')
        end = source.index('*** END OF THE PROJECT GUTENBERG EBOOK')
        text = source[begin:end]
        # For these three source editions, contents entries are indented and
        # the actual chapter headings begin at column zero.
        headings = list(re.finditer(r'(?mi)^chapter[ \t]+[ivxlcdm]+\.?[ \t\r]*$', text))
        if len(headings) != expected:
            raise ValueError(f'Source heading inventory differs for {ebook}')
        segmentation = segment_longform(text, segmentation_version=4)
        actual = {u['span']['start'] for u in segmentation['units'] if u['heading'] is not None}
        reference = {match.start() for match in headings}
        results.append({'ebook': ebook, 'source_sha256': digest, 'bytes': len(raw),
            'expected_body_chapters': len(reference), 'detected_headings': len(actual),
            'matched_body_chapters': len(actual & reference),
            'extra_heading_boundaries': len(actual - reference),
            'missed_body_chapters': len(reference - actual),
            'source_reconstructed': ''.join(u['text'] for u in segmentation['units']) == text,
            'max_unit_characters': max(u['char_count'] for u in segmentation['units'])})
    print(json.dumps(results, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
