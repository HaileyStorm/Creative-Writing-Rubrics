"""Render the experimental direct poetry-vividness prompt without sending it."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent

def render(title, poem, context=None):
    if title is not None and (not isinstance(title, str) or not title.strip()):
        raise ValueError('title must be a nonempty string or None')
    if not isinstance(poem, str) or not poem.strip():
        raise ValueError('poem must be nonempty')
    if context is not None and (not isinstance(context, str) or not context.strip()):
        raise ValueError('context must be a nonempty string or None')
    instruction = (HERE / 'instruction.txt').read_bytes().decode('utf-8')
    fields = {'title': title, 'poem': poem.rstrip()}
    if context is not None:
        fields['context'] = context.rstrip()
    payload = json.dumps(fields, ensure_ascii=False, separators=(',', ':'))
    return (instruction + payload + '\n').encode('utf-8')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    title = parser.add_mutually_exclusive_group(required=True)
    title.add_argument('--title')
    title.add_argument('--untitled', action='store_true')
    parser.add_argument('--poem', type=Path, required=True)
    parser.add_argument('--context', type=Path)
    args = parser.parse_args()
    context = args.context.read_bytes().decode('utf-8') if args.context is not None else None
    sys.stdout.buffer.write(render(args.title, args.poem.read_bytes().decode('utf-8'), context))

if __name__ == '__main__':
    main()
