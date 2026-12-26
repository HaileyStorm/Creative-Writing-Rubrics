"""Predict gains with a supplied counterpart. Use only development poems."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from predict import SOURCE, development, scoring


def predict(path, folder):
    score, metadata = scoring(folder)
    priors, out = {}, {}
    for i,r in development(path).items():
        terms = r["prompt"].split()
        theme, image = terms[0], terms[-1]
        out[i] = {}
        for key, probe, target in [
            ("theme", f"The image is {image}. The theme is", theme),
            ("image", f"The theme is {theme}. The image is", image),
        ]:
            if (probe,target) not in priors:
                priors[probe,target] = score("",probe,target)
            out[i][key] = round(score(r["poem"],probe,target)-priors[probe,target], 6)
    return dict(source=SOURCE, rows=out, **metadata)


if __name__ == "__main__":
    data = predict(Path(sys.argv[1]), Path(sys.argv[2]))
    raw = (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode()
    with Path(sys.argv[3]).open("xb") as f:
        f.write(raw)
    print(len(data["rows"]), sha256(raw).hexdigest())
