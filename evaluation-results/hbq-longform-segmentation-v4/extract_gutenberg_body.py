"""Extract the marked body of a Gutenberg UTF-8 ebook, preserving its bytes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

START = re.compile(rb'^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK [^\r\n]* \*\*\*\r?\n', re.MULTILINE)
END = re.compile(rb'^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK [^\r\n]* \*\*\*(?:\r?\n|$)', re.MULTILINE)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path, help='new output file; existing files are never overwritten')
    args = parser.parse_args()
    raw = args.source.read_bytes()
    starts, ends = list(START.finditer(raw)), list(END.finditer(raw))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        parser.error('expected exactly one ordered pair of Gutenberg ebook markers')
    start, end = starts[0].end(), ends[0].start()
    body = raw[start:end]
    if not body.strip(): parser.error('the marked body is empty')
    try: body.decode('utf-8')
    except UnicodeDecodeError: parser.error('the marked body is not UTF-8')
    with args.output.open('xb') as f: f.write(body)
    print(json.dumps({'source_sha256': sha256(raw).hexdigest(),
                      'body_sha256': sha256(body).hexdigest(),
                      'body_byte_start': start, 'body_byte_end': end,
                      'body_bytes': len(body)}, sort_keys=True))

if __name__ == '__main__': main()
