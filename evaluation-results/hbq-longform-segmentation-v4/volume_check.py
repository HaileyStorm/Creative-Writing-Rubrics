"""Reproduce the opt-in volume placement check on the exact pg158 edition."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from reproduce import SOURCES, segment_longform


def check(path):
    raw = path.read_bytes()
    count, pin = SOURCES[158]
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Different Emma edition")
    text = raw.decode("utf-8")
    volumes = [m.start() for m in re.finditer(r"(?m)^VOLUME [IVX]+\r?$", text)]
    chapters = list(re.finditer(r"(?m)^CHAPTER ([IVXLCDM]+)\r?$", text))
    if len(chapters) != count or len(volumes) != 3:
        raise ValueError("Unexpected source headings")
    result = {}
    for version in (9,10):
        units = segment_longform(text, segmentation_version=version)["units"]
        observed = [(u["span"]["start"],u["heading"]) for u in units if u["heading"]]
        parents = iter(volumes)
        expected = [(next(parents) if version == 10 and m[1] == "I" else m.start(),
                     m.group().strip()) for m in chapters]
        if observed != expected or "".join(u["text"] for u in units).encode() != raw:
            raise ValueError("Chapter sequence or source bytes differ")
        result[version] = dict(chapters=len(observed), units=len(units),
                               volume_units=[u["ordinal"] for u in units
                                             if any(u["span"]["start"] <= v < u["span"]["end"]
                                                    for v in volumes)])
    return result


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]))))
