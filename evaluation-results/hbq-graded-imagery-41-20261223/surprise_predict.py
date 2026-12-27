"""Masked-word surprise on the original poem texts. No reader inputs."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import numpy as np
import onnxruntime as ort
import tokenizers

from evidence_repeat import checked
from repeat_metrics import FIRST, load

MODEL = "42d4a69e276e04bffeec2ec3830e9f43bf057f6f364c6481986dcc4705c46f30"
TOKENIZER = "bf1b59b7b11c95f194f51708d918eea378e09d05f84c0e1656dc5180e8117088"


def predict(study, folder):
    tok = tokenizers.Tokenizer.from_str(checked(folder/"tokenizer.json",TOKENIZER).decode())
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    model = ort.InferenceSession(checked(folder/"model_quantized.onnx",MODEL),opts,
                                 providers=["CPUExecutionProvider"])
    rows = []
    for r in load(study/"predictions-v1.private.json", FIRST)["rows"]:
        text = checked(study/"prepared-v1"/r["case_id"]/"story.txt",r["story_sha256"]).decode()
        words = re.findall(r"\w+|[^\w\s]",text)
        pieces = [tok.encode(w,add_special_tokens=False).ids for w in words]
        ids = [101,*(x for group in pieces for x in group),102]
        if len(ids)>512:
            raise ValueError("Unexpected truncation")
        values = []
        pos = 1
        for w,group in zip(words,pieces,strict=True):
            start = pos
            pos += len(group)
            if not w.isalpha() or w.casefold() in {"like","as"}:
                continue
            if not group or min(group)<=103:
                raise ValueError("Unknown target")
            x = np.array([ids],dtype=np.int64)
            x[0,start:pos] = 103
            logits, = model.run(["logits"],dict(input_ids=x,attention_mask=np.ones_like(x),
                                                token_type_ids=np.zeros_like(x)))
            y = logits[0,start:pos].astype(np.float64)
            y -= y.max(axis=1,keepdims=True)
            loss = np.log(np.exp(y).sum(axis=1))-y[np.arange(len(group)),group]
            values.append(float(loss.mean()))
        rows.append(dict(source=r["story_sha256"],losses=values))
    if len(rows)!=41 or sum(len(r["losses"]) for r in rows)!=348:
        raise ValueError("Target set changed")
    return dict(model=MODEL,tokenizer=TOKENIZER,runtime=ort.__version__,
                tokenizers=tokenizers.__version__,numpy=np.__version__,threads=2,rows=rows)


if __name__=="__main__":
    out = predict(Path(sys.argv[1]),Path(sys.argv[2]))
    raw = (json.dumps(out,sort_keys=True,allow_nan=False)+"\n").encode()
    with Path(sys.argv[3]).open("xb") as f:
        f.write(raw)
    print(sha256(raw).hexdigest())
