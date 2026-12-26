"""Offline contextual restoration, without any access to human rating fields."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import onnxruntime as ort
import tokenizers

from partition import SOURCE, partition, segments

MODEL = "42d4a69e276e04bffeec2ec3830e9f43bf057f6f364c6481986dcc4705c46f30"
TOKENIZER = "bf1b59b7b11c95f194f51708d918eea378e09d05f84c0e1656dc5180e8117088"


def predict(path, folder):
    _, rows = partition(path)

    def read(name, pin):
        raw = (folder/name).read_bytes()
        if sha256(raw).hexdigest() != pin:
            raise ValueError("Model changed")
        return raw

    tokenizer = tokenizers.Tokenizer.from_str(read("tokenizer.json", TOKENIZER).decode())
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    model = ort.InferenceSession(read("model_quantized.onnx", MODEL), opts,
                                 providers=["CPUExecutionProvider"])

    def encode(text):
        return tokenizer.encode(text, add_special_tokens=False).ids

    def restore(left, target, right):
        if not target or min(target) <= 103 or len(left)+len(target)+len(right)>510:
            raise ValueError("Unexpected tokenization")
        x = np.array([[101, *left, *([103]*len(target)), *right, 102]], dtype=np.int64)
        logits, = model.run(["logits"], dict(input_ids=x, attention_mask=np.ones_like(x),
                                              token_type_ids=np.zeros_like(x)))
        start = 1+len(left)
        y = logits[0,start:start+len(target)].astype(float)
        y -= y.max(axis=1, keepdims=True)
        return float((y[np.arange(len(target)),target]-np.log(np.exp(y).sum(axis=1))).mean())

    output = {}
    for i, row in sorted(rows.items()):
        prefix, words, suffix = segments(row)
        a, b = map(encode, words)
        output[str(i)] = [[restore(left, a, b+right), restore(left+a, b, right)]
                          for left,right in [([], []), (encode(prefix), encode(suffix))]]
    return dict(source=SOURCE, model=MODEL, tokenizer=TOKENIZER, threads=2, rows=output,
                runtime=ort.__version__, tokenizers=tokenizers.__version__, numpy=np.__version__)


if __name__ == "__main__":
    data = predict(Path(sys.argv[1]), Path(sys.argv[2]))
    raw = (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode()
    with Path(sys.argv[3]).open("xb") as f:
        f.write(raw)
    print(len(data["rows"]), sha256(raw).hexdigest())
