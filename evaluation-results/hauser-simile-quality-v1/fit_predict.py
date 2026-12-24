"""Local development prediction only; writes no text or human ratings."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np
import onnxruntime as ort
import tokenizers

from analyze import partition

MODEL = "42d4a69e276e04bffeec2ec3830e9f43bf057f6f364c6481986dcc4705c46f30"
TOKENIZER = "bf1b59b7b11c95f194f51708d918eea378e09d05f84c0e1656dc5180e8117088"


def checked(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Model input differs")
    return raw


def predict(path, folder):
    groups, inventory = partition(path)
    ids = {i for group in groups for i in group}
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = {i:(r["literal_sentences"],r["similes"]) for i,r in enumerate(csv.DictReader(f)) if i in ids}
    tokenizer = tokenizers.Tokenizer.from_str(checked(folder/"tokenizer.json",TOKENIZER).decode())
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    model = ort.InferenceSession(checked(folder/"model_quantized.onnx",MODEL), options,
                                 providers=["CPUExecutionProvider"])

    def tokens(text):
        return re.findall(r"\w+|[^\w\s]", text)

    def encode(word):
        parts = tokenizer.encode(word, add_special_tokens=False).ids
        if not parts or min(parts) <= 103:
            raise ValueError("Invalid WordPiece")
        return parts

    def score(prefix, word, suffix, context):
        a = [101,*prefix,*([103]*len(word)),*suffix,102]
        b = [*context,102] if context else []
        if len(a)+len(b)>512:
            raise ValueError("Input too long")
        x = np.array([a+b], dtype=np.int64)
        types = np.array([[0]*len(a)+[1]*len(b)], dtype=np.int64)
        logits = model.run(["logits"], dict(input_ids=x, attention_mask=np.ones_like(x), token_type_ids=types))[0]
        start = 1+len(prefix)
        y = logits[0,start:start+len(word)].astype(np.float64)
        y -= y.max(axis=1,keepdims=True)
        return float((y[np.arange(len(word)),word] - np.log(np.exp(y).sum(axis=1))).mean())

    literals = [[p for w in tokens(rows[g[0]][0]) for p in encode(w)] for g in groups]
    output = {}
    for j, group in enumerate(groups):
        other = sorted((k for k in range(len(groups)) if k!=j),
                       key=lambda k: abs(len(literals[k])-len(literals[j])))[:2]
        for i in group:
            literal, rewrite = rows[i]
            known = set(tokens(literal.casefold())) | {"like","as"}
            words = tokens(rewrite)
            pieces = [encode(w) for w in words]
            values = []
            for n,w in enumerate(words):
                if not w.isalpha() or w.casefold() in known:
                    continue
                left = [p for part in pieces[:n] for p in part]
                right = [p for part in pieces[n+1:] for p in part]
                values.append([score(left,pieces[n],right,c) for c in
                               ([],literals[j],literals[other[0]],literals[other[1]])])
            output[str(i)] = values
    return dict(rows=output, inventory=inventory, model=MODEL, tokenizer=TOKENIZER,
                runtime=ort.__version__, tokenizers=tokenizers.__version__, numpy=np.__version__, threads=2)


if __name__ == "__main__":
    data = predict(Path(sys.argv[1]),Path(sys.argv[2]))
    raw = (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode()
    with Path(sys.argv[3]).open("xb") as f:
        f.write(raw)
    print(len(data["rows"]),sum(map(len,data["rows"].values())),sha256(raw).hexdigest())
