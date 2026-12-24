"""Local-only whole-token masking, original DH transcript only."""
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import sys

import numpy as np
import onnxruntime as ort
import tokenizers

from prepare import blocks, manifest

HERE = Path(__file__).resolve().parent
MODEL = "42d4a69e276e04bffeec2ec3830e9f43bf057f6f364c6481986dcc4705c46f30"
TOKENIZER = "bf1b59b7b11c95f194f51708d918eea378e09d05f84c0e1656dc5180e8117088"


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Different model or tokenizer")
    return raw


def predict(style, emotion, folder):
    inputs = manifest(style, emotion)
    if inputs != json.loads((HERE / "manifest.json").read_bytes()):
        raise ValueError("Different study inputs")
    folder = Path(folder)
    tokenizer = tokenizers.Tokenizer.from_str(checked(folder/"tokenizer.json", TOKENIZER).decode())
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(checked(folder/"model_quantized.onnx", MODEL), options,
                                   providers=["CPUExecutionProvider"])
    calls = 0

    def surprise(left, word, right):
        nonlocal calls
        ids = np.array([[101, *left, *([103]*len(word)), *right, 102]], dtype=np.int64)
        feeds = dict(input_ids=ids, attention_mask=np.ones_like(ids), token_type_ids=np.zeros_like(ids))
        logits = session.run(["logits"], feeds)[0]
        calls += 1
        target = logits[0, 1+len(left):1+len(left)+len(word)].astype(np.float64)
        target -= target.max(axis=1, keepdims=True)
        losses = np.log(np.exp(target).sum(axis=1)) - target[np.arange(len(word)), word]
        return float(losses.mean())

    isolated = {}
    rows = []
    for clip, group in groupby(blocks(style, emotion), key=lambda x: x[0]):
        spans = list(group)
        words = [w for _, _, chunk in spans for w in chunk]
        pieces = [tuple(tokenizer.encode(w, add_special_tokens=False).ids) for w in words]
        if any(not p or min(p) <= 103 for p in pieces):
            raise ValueError("Empty, unknown or special token")
        if [x for p in pieces for x in p] != tokenizer.encode(" ".join(words), add_special_tokens=False).ids:
            raise ValueError("Inconsistent token boundaries")
        i = 0
        for _, pos, span in spans:
            values = []
            for _ in span:
                p = pieces[i]
                if p not in isolated:
                    isolated[p] = surprise([], p, [])
                entry = [len(p), isolated[p]]
                for width in (4, 8):
                    left = [x for part in pieces[max(0, i-width):i] for x in part]
                    right = [x for part in pieces[i+1:i+1+width] for x in part]
                    entry.append(surprise(left, p, right))
                values.append(entry)
                i += 1
            rows.append(dict(clip=clip, pos=pos, values=values))
    return dict(rows=rows, calls=calls, unique_isolated=len(isolated), model=MODEL, tokenizer=TOKENIZER,
                input_sha256=inputs["DH_1st"]["input_sha256"], runtime=ort.__version__,
                tokenizers=tokenizers.__version__, numpy=np.__version__, threads=2)


if __name__ == "__main__":
    print(json.dumps(predict(*sys.argv[1:]), sort_keys=True, allow_nan=False))
