"""Construct a story-disjoint feedback panel. No rating fields used."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import sys
import zipfile

ARCHIVE = "2f4bba59a6bd85a26607f33a855a7d1aaedff1db6901e09b73712c4e9e2fbcfd"
PLAN = "a65662ad356cb2aff3e15445eb5d8e814cc2ab2afafc4c7cb7ea6ba4cae0b58f"


def digest(value):
    return sha256(value).hexdigest()


def tokens(text):
    return re.findall("[a-z0-9]+", text.casefold())


def select(root):
    plan = (root/"matched-feedback-plan-v1.json").read_bytes()
    archive = root/"data.zip"
    if digest(plan) != PLAN or digest(archive.read_bytes()) != ARCHIVE:
        raise ValueError("Source mismatch")
    excluded = {"209"} | {str(p["group"][0]) for p in json.loads(plan)["pairs"]}
    groups = defaultdict(list)
    owners = {}
    with zipfile.ZipFile(archive) as z, z.open("data/human_ratings.jsonl") as f:
        for line in f:
            r = json.loads(line)
            seed = str(r["story_id"])
            for text in (r["gold_story"], r["story"]):
                key = tuple(tokens(text))
                if owners.setdefault(key, seed) != seed:
                    raise ValueError("Cross-seed story overlap")
            if seed not in excluded:
                groups[seed,r["noise"],r["story"],r["prompt"],r["nshot"]].append(r)
    paired = defaultdict(list)
    for key, records in groups.items():
        for a,b in combinations(records,2):
            if a["model"] != b["model"]:
                paired[key[0]].append((a,b))
    if len(paired)!=115 or sum(map(len,paired.values()))!=148:
        raise ValueError("Unexpected inventory")
    ordered = sorted(paired, key=lambda s:digest(("cwr-feedback-anchor-v1:"+s).encode()))
    return {s:paired[s] for s in ordered[::2]}


def predict(panel):
    docs = {s: set(w for pair in pairs for w in tokens(pair[0]["story"]))
            for s,pairs in panel.items()}
    freq = Counter(w for doc in docs.values() for w in doc)
    out = {}
    for pairs in panel.values():
        for pair in pairs:
            for r in pair:
                a,b = tokens(r["feedback"]), tokens(r["story"])
                shared = set(a) & set(b)
                tri = {tuple(a[i:i+3]) for i in range(len(a)-2)}
                story_tri = {tuple(b[i:i+3]) for i in range(len(b)-2)}
                out[r["example_id"]] = dict(anchors=sum(freq[w] <= 2 for w in shared),
                    shared=len(shared), length=len(a), constant=0,
                    trigram=[len(tri & story_tri),len(tri)] if tri else None)
    return out


if __name__ == "__main__":
    panel = select(Path(sys.argv[1]))
    scores = predict(panel)
    print(len(panel), sum(map(len,panel.values())), len(scores),
          digest(json.dumps(sorted(scores.items()),separators=(",",":")).encode()))
