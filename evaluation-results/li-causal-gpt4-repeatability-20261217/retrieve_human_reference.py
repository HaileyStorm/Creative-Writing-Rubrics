"""Privately retain pinned public reference files; output aggregate metadata only."""
import argparse
import base64
from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).parent
REV = "ab8ca901c5f9d9b0c117889db5acc180a5c2ed9e"
BASE = "repos/xianNeuro/agency-personalizes-episodic-memory/contents/supplement/chatGPT/human_causal-rating/cyoa_rom"
PATTERN = re.compile(r"sub(?:3_4003|4_4004|14_4014)_rate[-_]causal_[0-9a-f]+\.xlsx")


def api(path):
    return json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True).stdout)


def main():
    global ROOT
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    ROOT = args.output_dir
    ROOT.mkdir(parents=True, exist_ok=True)
    items = api(f"{BASE}?ref={REV}")
    if not isinstance(items, list) or any(x["type"] != "file" or not PATTERN.fullmatch(x["name"]) for x in items):
        raise ValueError("Unexpected reference inventory")
    counts = Counter(x["name"].split("_")[1] for x in items)
    if counts != Counter({"4003": 9, "4004": 8, "4014": 7}):
        raise ValueError("Unexpected per-path counts")
    folder = ROOT / "human-reference-private"
    folder.mkdir(exist_ok=True)
    records = []
    for item in sorted(items, key=lambda x: x["name"]):
        obj = api(f"{BASE}/{item['name']}?ref={REV}")
        if obj["encoding"] != "base64" or obj["sha"] != item["sha"]:
            raise ValueError("Unexpected source response")
        data = base64.b64decode(obj["content"])
        if len(data) != item["size"] or sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != item["sha"]:
            raise ValueError("Source blob mismatch")
        target = folder / item["name"]
        if target.exists():
            if target.read_bytes() != data:
                raise ValueError("Existing file differs")
        else:
            with target.open("xb") as f:
                f.write(data)
        records.append({"name": item["name"], "bytes": len(data), "git_blob": item["sha"], "sha256": sha256(data).hexdigest()})
    manifest = {"revision": REV, "files": records, "scope": "private original human reference files"}
    encoded = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    with (ROOT / "human-reference-manifest.private.json").open("xb") as f:
        f.write(encoded)
    print("files", len(records), "per_path", dict(counts), "manifest_sha256", sha256(encoded).hexdigest())


if __name__ == "__main__":
    main()
