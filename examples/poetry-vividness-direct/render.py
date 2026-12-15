"""Render the experimental direct poetry-vividness prompt without sending it."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent

def render(title, poem):
    if not title.strip() or not poem.strip():
        raise ValueError('title and poem must be nonempty')
    instruction = (HERE / 'instruction.txt').read_bytes().decode('utf-8')
    payload = json.dumps({'title': title, 'poem': poem.rstrip()}, ensure_ascii=False, separators=(',', ':'))
    return (instruction + payload + '\n').encode('utf-8')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--title', required=True)
    parser.add_argument('--poem', type=Path, required=True)
    args = parser.parse_args()
    sys.stdout.buffer.write(render(args.title, args.poem.read_bytes().decode('utf-8')))

if __name__ == '__main__':
    main()
