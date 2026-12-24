# Does the source predict the new words of a simile?

Development only. Freeze before model scoring, after seeing the
[previous results](README.md) and checking token coverage. Use only the
same 21 groups, 73 rewrites and three quality columns. Keep all other
ratings and reserve groups out. A rewrite may read fluently while
conveying little of the source meaning. Test whether the source helps
predict the words added by the rewrite, beyond unrelated context.

Use the local quantized multilingual BERT and tokenizer pinned in
[the Dutch study](../dutch-style-localization-v1/predict.py). Split
both texts into Unicode word runs or single non-whitespace punctuation
characters. Select alphabetic rewrite tokens absent from the case-folded
source word set except “like” and “as”. These are proxies, not verified
image spans. All three rewrites with no such word get neutral fit zero.
Report the sensitivity dropping pairs involving them. No imputation of
missing labels or model failures.

For each selected occurrence mask all its WordPieces together. Input:
CLS, tokenized rewrite with this mask, SEP, tokenized literal, SEP;
use segment 1 for the literal and final SEP. Clip neither sentence.
Average natural-log probabilities across masked pieces then occurrences.
Subtract the score under each of two unrelated development literals
nearest in tokenized length (break ties by group order). Primary fit
is the mean of those two differences, higher better. Compare the two
individual differences for sensitivity, not independent repetition.
The counterfactual literals may share vocabulary. Also compare mean
source-free log probability (omit the second segment; zero for empty)
and number of selected occurrences. Do not interpret neutral log
probability as perfect fluency; use the nonempty sensitivity.

Apply the [existing protocol](PROTOCOL.md) for equal-source strict
quality credit, source bootstrap, ties and paired contrasts. Compare
with HAUSER Quality, BERTScore large, longer rewrite, Jaccard and
source-free log probability. Require primary credit at least .60,
at least .03 above every comparator, and positive gains against all
five on the nonempty sensitivity to justify planning a reserve study.
No automatic reserve access. No fitting, model training, external
text transmission, reader recruitment or change to CWR scoring.
This is an exploratory test of source fit, not a poetry grade.
