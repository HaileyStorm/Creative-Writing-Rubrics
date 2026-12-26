"""Offline inference on six prompts; output contains no evaluator fields."""
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import sys

SOURCE = "b8432296961761c01ed19147d05ac7500b2cf085291eccf66334a4292c8cd37e"
MODEL = "42d4a69e276e04bffeec2ec3830e9f43bf057f6f364c6481986dcc4705c46f30"
TOKENIZER = "bf1b59b7b11c95f194f51708d918eea378e09d05f84c0e1656dc5180e8117088"


def checked(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Different file: "+path.name)
    return raw


def development(path):
    rows = list(csv.DictReader(StringIO(checked(path, SOURCE).decode("utf-8-sig"))))
    prompts = {r["prompt"] for r in rows}
    exposed = {"anger is wood", "surrender is a book"}
    rest = sorted(prompts-exposed, key=lambda p: sha256(p.encode()).digest())
    if len(rows) != 186 or len(prompts) != 10 or len(rest) != 8:
        raise ValueError("Unexpected inventory")
    return {str(i): r for i,r in enumerate(rows) if r["prompt"] in exposed.union(rest[:4])}


def scoring(folder):
    import numpy as np
    import onnxruntime as ort
    import tokenizers

    tok = tokenizers.Tokenizer.from_str(checked(folder/"tokenizer.json", TOKENIZER).decode())
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    model = ort.InferenceSession(checked(folder/"model_quantized.onnx", MODEL), opts,
                                 providers=["CPUExecutionProvider"])

    def ids(s):
        return tok.encode(s, add_special_tokens=False).ids

    def score(body, probe, word):
        prefix, target = ids(body+" "+probe), ids(word)
        if not target or min(target) <= 103 or len(prefix)+len(target) > 509:
            raise ValueError("Unexpected tokens")
        x = np.array([[101, *prefix, *([103]*len(target)), *target_end, 102]], dtype=np.int64)
        logits, = model.run(["logits"], dict(input_ids=x, attention_mask=np.ones_like(x),
                                              token_type_ids=np.zeros_like(x)))
        start = 1+len(prefix)
        y = logits[0,start:start+len(target)].astype(float)
        y -= y.max(axis=1, keepdims=True)
        return float((y[np.arange(len(target)),target]-np.log(np.exp(y).sum(axis=1))).mean())

    target_end = ids(".")
    if len(target_end) != 1:
        raise ValueError("Probe ending")
    return score, dict(model=MODEL, tokenizer=TOKENIZER, threads=2, runtime=ort.__version__,
                       tokenizers=tokenizers.__version__, numpy=np.__version__)


def predict(path, folder):
    score, metadata = scoring(folder)
    priors, out = {}, {}
    for i,r in development(path).items():
        body = r["poem"]
        terms = r["prompt"].split()
        nouns = (terms[0], terms[-1])
        pattern = re.compile(r"\b(?:"+"|".join(map(re.escape,nouns))+r")\b", re.I)
        hits = Counter(pattern.findall(body.lower()))
        hidden = pattern.sub("…", body)
        result = dict(words=len(body.split()), distinct=len(hits), mentions=sum(hits.values()))
        for key, prompt, noun in zip(("theme","image"), ("The theme is","The image is"), nouns, strict=True):
            if noun not in priors:
                priors[noun] = score("",prompt,noun)
            result[key] = round(score(hidden,prompt,noun)-priors[noun], 6)
            result[key+"_visible"] = round(score(body,prompt,noun)-priors[noun], 6)
        out[i] = result
    return dict(source=SOURCE, rows=out, **metadata)


if __name__ == "__main__":
    data = predict(Path(sys.argv[1]), Path(sys.argv[2]))
    raw = (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode()
    with Path(sys.argv[3]).open("xb") as f:
        f.write(raw)
    print(len(data["rows"]), sha256(raw).hexdigest())
