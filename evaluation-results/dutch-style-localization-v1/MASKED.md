# Can local context locate distinctive wording?

Development screen on the already analyzed first-person DH transcript
only. No access to DM scores. The [listener task](README.md) involved
audio; this is a text-only test of predictability as a possible style
signal, not a holistic literary assessment or a CWR score.

Before extracting model scores, fix the following comparison:

* Primary: mean contextual surprise. Mask all wordpieces of one
  whitespace token at once, including attached punctuation. Supply up to
  eight preceding and eight following words within the clip. Average
  negative natural log probabilities of the original pieces, then average
  words equally within each of the frozen 124 spans. Higher predicts
  greater endorsement. These are masked marginals, not joint likelihood.
* Controls: same masks alone between boundary tokens, piece count per
  word, and the existing mean word length. Secondary: contextual minus
  isolated surprise to ask whether a phrase is unexpected even for its
  vocabulary. No panel ratings, labels, timing or other metadata as inputs.
* Measure context sensitivity with the same model and four words per
  side versus eight. Count stable strict, reversed, tied twice and tied
  once, reader-correct and incorrect twice, and absolute score drift.
  This is a context change, not repeat grading. There is no sampling,
  second judge, or bounded rating scale for surprise.

Keep the same 818 strict panel comparisons and the 287 where emotion
and style favor opposite spans. Report half-tie credits, the original
individual-listener comparison and paired differences under each
leave-one-clip-out deletion. Also check primary vs length on their
strict disagreements. Require primary credit above length and isolated
surprise across all nine omissions, plus no loss to length against
individual listeners or on opposing pairs, before considering a new
story. These are development criteria, not a significance test. No
automatic reserve use or tuning. The span boundaries and controls were
fixed earlier; the development ratings and baseline results were known
when choosing this mechanism.

Use only the local CPU with [Xenova's ONNX export](https://huggingface.co/Xenova/bert-base-multilingual-cased/tree/17016e764a76e30ed904bc251df4510f27b7f23f)
of [multilingual cased BERT](https://huggingface.co/google-bert/bert-base-multilingual-cased).
Put `tokenizer.json` and `onnx/model_quantized.onnx` side by side in
MODEL_DIR. No remote inference. Run `python -B predict.py STYLE.xlsx
EMOTION.xlsx MODEL_DIR` and save stdout privately. Pass that file to
`python -B score.py STYLE.xlsx EMOTION.xlsx PREDICTIONS.json`.
The model weights and both workbooks are external inputs; publish only
aggregate statistics. Prior exposure during model pretraining is unknown.
