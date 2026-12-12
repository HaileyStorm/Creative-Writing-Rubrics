"""Create a UTF-8 Gutenberg excerpt beginning at a chosen detected heading."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from hbqrs import longform

START = re.compile(rb'^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK [^\r\n]* \*\*\*\r?\n', re.MULTILINE)
END = re.compile(rb'^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK [^\r\n]* \*\*\*(?:\r?\n|$)', re.MULTILINE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path, help='new output file; existing files are never overwritten')
    parser.add_argument('--heading', required=True, help='exact detected heading to begin at')
    args = parser.parse_args()
    raw = args.source.read_bytes()
    starts, ends = list(START.finditer(raw)), list(END.finditer(raw))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        parser.error('expected exactly one ordered pair of Gutenberg ebook markers')
    body_start, body_end = starts[0].end(), ends[0].start()
    body_bytes = raw[body_start:body_end]
    try:
        body_text = body_bytes.decode('utf-8')
    except UnicodeDecodeError:
        parser.error('the marked body is not UTF-8')
    if not body_text.strip():
        parser.error('the marked body is empty')
    units = longform.segment_longform(body_text, segmentation_version=6)['units']
    matches = [unit for unit in units if unit['heading'] == args.heading]
    if len(matches) != 1:
        parser.error('the selected detected heading must occur exactly once')
    offset_chars = matches[0]['span']['start']
    offset_bytes = len(body_text[:offset_chars].encode('utf-8'))
    start = body_start + offset_bytes
    excerpt = raw[start:body_end]
    with args.output.open('xb') as stream:
        stream.write(excerpt)
    print(json.dumps({
        'source_sha256': sha256(raw).hexdigest(),
        'marked_body_sha256': sha256(body_bytes).hexdigest(),
        'selected_heading': args.heading,
        'segmentation_version': 6,
        'segmenter_sha256': sha256(Path(longform.__file__).read_bytes()).hexdigest(),
        'discarded_body_prefix_sha256': sha256(raw[body_start:start]).hexdigest(),
        'discarded_body_prefix_bytes': offset_bytes,
        'excerpt_sha256': sha256(excerpt).hexdigest(),
        'excerpt_byte_start': start, 'excerpt_byte_end': body_end,
        'excerpt_bytes': len(excerpt),
    }, sort_keys=True))


if __name__ == '__main__':
    main()
