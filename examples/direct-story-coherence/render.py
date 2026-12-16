"""Render the experimental direct coherence prompt without sending it."""
import argparse
from pathlib import Path
import sys

from hbqrs.direct_coherence import prepare

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--title", required=True)
parser.add_argument("--story", type=Path, required=True)
args = parser.parse_args()
sys.stdout.buffer.write(prepare(args.title, args.story.read_bytes().decode("utf-8"))[0])
